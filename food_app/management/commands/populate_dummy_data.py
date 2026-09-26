import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from food_app.models import Restaurant, Category, MenuItem, Order, OrderItem

class Command(BaseCommand):
    help = 'Populates the database with up to 50 realistic dummy data entries.'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting database population...')

        # 1. Create Users
        users = []
        for i in range(1, 11):
            username = f'customer{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username=username, password='password123')
                users.append(user)
            else:
                users.append(User.objects.get(username=username))

        owner, _ = User.objects.get_or_create(username='restaurant_owner', defaults={'password': 'password123'})

        # 2. Create Categories
        categories_data = ['Burgers', 'Pizza', 'Asian', 'Desserts', 'Beverages']
        categories = []
        for cat_name in categories_data:
            cat, _ = Category.objects.get_or_create(name=cat_name)
            categories.append(cat)

        # 3. Create Restaurants
        restaurants_data = [
            {'name': 'Burger King', 'address': '123 Fast Food Ln'},
            {'name': 'Pizza Hut', 'address': '456 Slice Ave'},
            {'name': 'Wok This Way', 'address': '789 Noodle St'},
            {'name': 'Sweet Treats', 'address': '101 Sugar Blvd'},
            {'name': 'Coffee House', 'address': '202 Brew Rd'},
        ]
        restaurants = []
        for r_data in restaurants_data:
            rest, _ = Restaurant.objects.get_or_create(
                name=r_data['name'], 
                defaults={'owner': owner, 'address': r_data['address'], 'description': f"Best {r_data['name']} in town!"}
            )
            restaurants.append(rest)

        # 4. Create Menu Items (50 total)
        menu_items_data = [
            # Burgers
            ('Classic Cheeseburger', 5.99, 'Beef patty with cheese', categories[0], restaurants[0]),
            ('Double Bacon Burger', 8.99, 'Two patties with crispy bacon', categories[0], restaurants[0]),
            ('Spicy Chicken Sandwich', 6.49, 'Crispy chicken with spicy mayo', categories[0], restaurants[0]),
            ('Veggie Burger', 5.49, 'Plant-based patty', categories[0], restaurants[0]),
            ('BBQ Ring Burger', 7.99, 'Topped with onion rings and BBQ sauce', categories[0], restaurants[0]),
            
            # Pizza
            ('Margherita Pizza', 12.99, 'Classic tomato and mozzarella', categories[1], restaurants[1]),
            ('Pepperoni Feast', 14.99, 'Loaded with pepperoni', categories[1], restaurants[1]),
            ('Hawaiian Pizza', 13.99, 'Ham and pineapple', categories[1], restaurants[1]),
            ('Meat Lovers', 16.99, 'Sausage, pepperoni, bacon, ham', categories[1], restaurants[1]),
            ('Veggie Supreme', 13.99, 'Bell peppers, onions, mushrooms', categories[1], restaurants[1]),

            # Asian
            ('Pad Thai', 11.99, 'Stir-fried rice noodles', categories[2], restaurants[2]),
            ('Sweet & Sour Chicken', 10.99, 'Served with steamed rice', categories[2], restaurants[2]),
            ('Beef Broccoli', 12.49, 'Tender beef with fresh broccoli', categories[2], restaurants[2]),
            ('Spring Rolls (4)', 4.99, 'Crispy vegetable rolls', categories[2], restaurants[2]),
            ('Fried Rice', 8.99, 'Wok-fried rice with veggies', categories[2], restaurants[2]),

            # Desserts
            ('Chocolate Lava Cake', 6.99, 'Warm chocolate center', categories[3], restaurants[3]),
            ('Cheesecake Slice', 5.99, 'New York style', categories[3], restaurants[3]),
            ('Ice Cream Sundae', 4.99, 'Vanilla bean with chocolate syrup', categories[3], restaurants[3]),
            ('Apple Pie', 4.49, 'Warm apple filling with cinnamon', categories[3], restaurants[3]),
            ('Brownie', 3.99, 'Fudge chocolate brownie', categories[3], restaurants[3]),

            # Beverages
            ('Cola', 1.99, 'Chilled cola', categories[4], restaurants[4]),
            ('Diet Cola', 1.99, 'Zero calories', categories[4], restaurants[4]),
            ('Lemonade', 2.49, 'Freshly squeezed', categories[4], restaurants[4]),
            ('Iced Tea', 2.49, 'Sweetened iced tea', categories[4], restaurants[4]),
            ('Vanilla Milkshake', 4.99, 'Thick and creamy', categories[4], restaurants[4]),
        ]

        # Duplicate the above list slightly with variations to reach exactly 50 items
        for i in range(25):
            base_item = menu_items_data[i]
            menu_items_data.append((
                f"Large {base_item[0]}", 
                round(base_item[1] + 2.00, 2), 
                base_item[2] + " (Large portion)", 
                base_item[3], 
                base_item[4]
            ))

        menu_items = []
        for name, price, desc, cat, rest in menu_items_data:
            item, created = MenuItem.objects.get_or_create(
                name=name,
                defaults={'restaurant': rest, 'category': cat, 'description': desc, 'price': price}
            )
            menu_items.append(item)

        # 5. Create 50 Realistic Orders scattered across the last 30 days
        statuses = ['Delivered', 'Delivered', 'Delivered', 'Delivered', 'Pending', 'Preparing', 'Out for Delivery']
        
        # We need to manually set created_at, which auto_now_add prevents normally.
        # So we create the object, then use `.update()` to overwrite the timestamp.
        for i in range(50):
            customer = random.choice(users)
            # Pick a random restaurant for the order
            restaurant = random.choice(restaurants)
            # Get items only from that restaurant
            available_items = [m for m in menu_items if m.restaurant == restaurant]
            
            if not available_items:
                continue

            order = Order.objects.create(
                customer=customer,
                restaurant=restaurant,
                status=random.choice(statuses)
            )

            # Add 1 to 4 random items to the order
            num_items = random.randint(1, 4)
            order_items_to_add = random.sample(available_items, num_items)
            
            total = 0
            for item in order_items_to_add:
                qty = random.randint(1, 3)
                OrderItem.objects.create(
                    order=order,
                    menu_item=item,
                    quantity=qty,
                    price=item.price
                )
                total += item.price * qty

            order.total_price = total
            order.save()

            # Randomize the date within the last 30 days to make the analytics graph look good
            days_ago = random.randint(0, 29)
            random_time = timezone.now() - timedelta(days=days_ago, hours=random.randint(1, 23))
            
            # Force update the timestamp
            Order.objects.filter(id=order.id).update(created_at=random_time)

        self.stdout.write(self.style.SUCCESS('Successfully populated 50+ realistic dummy data entries!'))
