import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from food_app.models import MenuItem

image_map = {
    'Classic Cheeseburger': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd',
    'Double Bacon Burger': 'https://images.unsplash.com/photo-1594212202875-8d545a9ca3b8',
    'Spicy Chicken Sandwich': 'https://images.unsplash.com/photo-1606755962773-d324e0a13086',
    'Veggie Burger': 'https://images.unsplash.com/photo-1520072959219-c595dc870360',
    'BBQ Ring Burger': 'https://images.unsplash.com/photo-1586190848861-99aa4a171e90',
    
    'Margherita Pizza': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002',
    'Pepperoni Feast': 'https://images.unsplash.com/photo-1628840042765-356cda07504e',
    'Hawaiian Pizza': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38',
    'Meat Lovers': 'https://images.unsplash.com/photo-1513104890138-7c749659a591',
    'Veggie Supreme': 'https://images.unsplash.com/photo-1604382354936-07c5d9983bd3',
    
    'Pad Thai': 'https://images.unsplash.com/photo-1559314809-0d155014e29e',
    'Sweet & Sour Chicken': 'https://images.unsplash.com/photo-1525755662778-989d0524087e',
    'Beef Broccoli': 'https://images.unsplash.com/photo-1585032226651-759b368d7246',
    'Spring Rolls (4)': 'https://images.unsplash.com/photo-1548811579-017fb2a8f828',
    'Fried Rice': 'https://images.unsplash.com/photo-1603133872878-684f208fb84b',
    
    'Chocolate Lava Cake': 'https://images.unsplash.com/photo-1606313564200-e75d5e30476c',
    'Cheesecake Slice': 'https://images.unsplash.com/photo-1533134242443-d4fd215305ad',
    'Ice Cream Sundae': 'https://images.unsplash.com/photo-1563805042-7684c8a9e9ce',
    'Apple Pie': 'https://images.unsplash.com/photo-1568571780765-9276ac8b75a2',
    'Brownie': 'https://images.unsplash.com/photo-1600891964092-4316c288032e',
    
    'Cola': 'https://images.unsplash.com/photo-1622483767028-3f66f32aef97',
    'Diet Cola': 'https://images.unsplash.com/photo-1554866585-cd94860890b7',
    'Lemonade': 'https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd',
    'Iced Tea': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc',
    'Vanilla Milkshake': 'https://images.unsplash.com/photo-1572490122747-3968b75cc699'
}

params = "?auto=format&fit=crop&w=500&q=60"

print("Updating menu items with strictly unique images...")
for item in MenuItem.objects.all():
    base_name = item.name.replace('Large ', '')
    if base_name in image_map:
        item.image_url = image_map[base_name] + params
        item.save()

print("Images successfully updated!")
