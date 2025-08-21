from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Home & General Pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('my_orders/', views.my_orders, name='my_orders'),
    path('my_account/', views.my_account, name='my_account'),
    path('change-password/', views.change_password, name='change_password'),

    # Book Categories & Products
    path('all_books/', views.all_books, name='all_books'),
    path('computer_books/', views.computer_books, name='computer_books'),
    path('science_books/', views.science_books, name='science_books'),
    path('banking_books/', views.banking_books, name='banking_books'),

    # Cart & Checkout
    path('cart/add/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/view/', views.view_cart, name='view_cart'),
    path('cart/remove/<int:book_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('place_order/', views.place_order, name='place_order'),
    path('order_success/', views.order_success, name='order_success'),
    path('cancel_order/<int:order_id>/', views.cancel_order, name='cancel_order'),

    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', views.user_logout, name='logout'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
