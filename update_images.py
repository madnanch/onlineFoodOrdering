import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from food_app.models import Restaurant, MenuItem

# Unsplash Source URLs for random high quality food/restaurant images
RESTAURANT_IMAGES = [
    'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1552566626-52f8b828add9?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1550966871-3ed3cdb5ed0c?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1514933651103-005eec06c04b?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=800&q=80',
]

FOOD_IMAGES = [
    'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=500&q=60', # Burger
    'https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=500&q=60', # Pizza
    'https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=500&q=60', # Asian/Curry
    'https://images.unsplash.com/photo-1551024601-bec78aea704b?auto=format&fit=crop&w=500&q=60', # Dessert
    'https://images.unsplash.com/photo-1536935338788-846bb9981813?auto=format&fit=crop&w=500&q=60', # Drinks
    'https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=500&q=60', # Burger 2
    'https://images.unsplash.com/photo-1590947132387-155cc02f3212?auto=format&fit=crop&w=500&q=60', # Pizza 2
    'https://images.unsplash.com/photo-1585032226651-759b368d7246?auto=format&fit=crop&w=500&q=60', # Noodles
]

print("Updating restaurants...")
restaurants = Restaurant.objects.all()
for i, rest in enumerate(restaurants):
    rest.image_url = RESTAURANT_IMAGES[i % len(RESTAURANT_IMAGES)]
    rest.save()

print("Updating menu items...")
menu_items = MenuItem.objects.all()
for item in menu_items:
    # Try to intelligently assign based on category
    cat = item.category.name.lower() if item.category else ""
    if 'burger' in cat or 'burger' in item.name.lower():
        item.image_url = FOOD_IMAGES[0]
    elif 'pizza' in cat or 'pizza' in item.name.lower():
        item.image_url = FOOD_IMAGES[1]
    elif 'asian' in cat or 'roll' in item.name.lower() or 'rice' in item.name.lower() or 'thai' in item.name.lower():
        item.image_url = FOOD_IMAGES[7]
    elif 'dessert' in cat or 'cake' in item.name.lower() or 'pie' in item.name.lower() or 'ice cream' in item.name.lower():
        item.image_url = FOOD_IMAGES[3]
    elif 'beverage' in cat or 'cola' in item.name.lower() or 'tea' in item.name.lower():
        item.image_url = FOOD_IMAGES[4]
    else:
        item.image_url = random.choice(FOOD_IMAGES)
    item.save()

print("Images successfully assigned!")
