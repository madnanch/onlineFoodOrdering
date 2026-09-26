from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from .models import Order, Favorite, Restaurant, MenuItem, OrderItem
import pandas as pd
import plotly.express as px
from sklearn.linear_model import LinearRegression
from datetime import timedelta
from django.utils import timezone
import csv
from django.http import HttpResponse

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    favorites = Favorite.objects.filter(user=request.user).select_related('menu_item')
    return render(request, 'food_app/dashboard.html', {
        'orders': orders,
        'favorites': favorites
    })

def restaurant_list(request):
    restaurants = Restaurant.objects.all()
    return render(request, 'food_app/restaurant_list.html', {'restaurants': restaurants})

def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    menu_items = restaurant.menu_items.filter(is_available=True)
    user_favorites = []
    if request.user.is_authenticated:
        user_favorites = Favorite.objects.filter(user=request.user).values_list('menu_item_id', flat=True)
    return render(request, 'food_app/restaurant_detail.html', {'restaurant': restaurant, 'menu_items': menu_items, 'user_favorites': user_favorites})

@login_required
def toggle_favorite(request, item_id):
    menu_item = get_object_or_404(MenuItem, pk=item_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, menu_item=menu_item)
    if not created:
        favorite.delete()
    return redirect('restaurant_detail', pk=menu_item.restaurant.pk)

@login_required
def add_to_cart(request, item_id):
    menu_item = get_object_or_404(MenuItem, pk=item_id)
    cart = request.session.get('cart', {})
    
    if cart:
        first_item_id = next(iter(cart))
        first_item = MenuItem.objects.get(pk=first_item_id)
        if first_item.restaurant != menu_item.restaurant:
            cart = {}
            
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    request.session['cart'] = cart
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for item_id, quantity in cart.items():
        item = MenuItem.objects.get(pk=item_id)
        subtotal = item.price * quantity
        total += subtotal
        cart_items.append({'item': item, 'quantity': quantity, 'subtotal': subtotal})
        
    return render(request, 'food_app/cart.html', {'cart_items': cart_items, 'total': total})

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('restaurant_list')
        
    first_item_id = next(iter(cart))
    restaurant = MenuItem.objects.get(pk=first_item_id).restaurant
    
    total = sum(MenuItem.objects.get(pk=item_id).price * quantity for item_id, quantity in cart.items())
    
    order = Order.objects.create(
        customer=request.user,
        restaurant=restaurant,
        total_price=total,
        status='Pending'
    )
    
    for item_id, quantity in cart.items():
        item = MenuItem.objects.get(pk=item_id)
        OrderItem.objects.create(
            order=order,
            menu_item=item,
            quantity=quantity,
            price=item.price
        )
        
    request.session['cart'] = {}
    return redirect('order_status', order_id=order.id)

@login_required
def order_status(request, order_id):
    order = get_object_or_404(Order, pk=order_id, customer=request.user)
    return render(request, 'food_app/order_status.html', {'order': order})

@staff_member_required
def analytics_dashboard(request):
    thirty_days_ago = timezone.now() - timedelta(days=30)
    order_items = OrderItem.objects.filter(order__created_at__gte=thirty_days_ago)
    
    if not order_items.exists():
        return render(request, 'food_app/analytics.html', {'error': 'Not enough data for analytics. Wait for orders to come in.'})

    data = []
    for item in order_items:
        data.append({
            'date': item.order.created_at.date(),
            'item_name': item.menu_item.name,
            'quantity': item.quantity,
            'price': float(item.price * item.quantity)
        })
        
    df = pd.DataFrame(data)
    
    # 1. Visualization with Plotly
    item_sales = df.groupby('item_name')['quantity'].sum().reset_index().sort_values(by='quantity', ascending=False).head(10)
    fig_bar = px.bar(item_sales, x='item_name', y='quantity', title='Top 10 Menu Items (Last 30 Days)')
    bar_chart_html = fig_bar.to_html(full_html=False, include_plotlyjs='cdn')
    
    daily_revenue = df.groupby('date')['price'].sum().reset_index()
    fig_line = px.line(daily_revenue, x='date', y='price', title='Daily Revenue Trend')
    line_chart_html = fig_line.to_html(full_html=False, include_plotlyjs='cdn')
    
    # 2. Demand Prediction with Scikit-Learn
    top_5_items = item_sales['item_name'].head(5).tolist()
    predictions = []
    
    for item_name in top_5_items:
        item_df = df[df['item_name'] == item_name].copy()
        item_daily = item_df.groupby('date')['quantity'].sum().reset_index()
        
        date_range = pd.date_range(start=thirty_days_ago.date(), end=timezone.now().date())
        item_daily.set_index('date', inplace=True)
        item_daily = item_daily.reindex(date_range, fill_value=0).reset_index()
        item_daily.rename(columns={'index': 'date'}, inplace=True)
        
        item_daily['day_ordinal'] = item_daily['date'].map(pd.Timestamp.toordinal)
        
        X = item_daily[['day_ordinal']]
        y = item_daily['quantity']
        
        model = LinearRegression()
        model.fit(X, y)
        
        next_day = timezone.now().date() + timedelta(days=1)
        next_day_ordinal = pd.Timestamp(next_day).toordinal()
        # Suppress feature names warning by using a dataframe with the same column name
        next_day_df = pd.DataFrame({'day_ordinal': [next_day_ordinal]})
        pred_qty = max(0, int(round(model.predict(next_day_df)[0])))
        
        predictions.append({
            'item_name': item_name,
            'predicted_demand': pred_qty
        })
        
    context = {
        'bar_chart': bar_chart_html,
        'line_chart': line_chart_html,
        'predictions': predictions
    }
    
    return render(request, 'food_app/analytics.html', context)

@staff_member_required
def export_orders_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="orders_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Order ID', 'Date', 'Customer', 'Restaurant', 'Status', 'Total Price', 'Item', 'Quantity', 'Item Price'])
    
    order_items = OrderItem.objects.select_related('order', 'menu_item', 'order__customer', 'order__restaurant').all().order_by('-order__created_at')
    
    for item in order_items:
        writer.writerow([
            item.order.id,
            item.order.created_at.strftime('%Y-%m-%d %H:%M'),
            item.order.customer.username,
            item.order.restaurant.name,
            item.order.status,
            item.order.total_price,
            item.menu_item.name,
            item.quantity,
            item.price
        ])
        
    return response
