from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout,authenticate
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.core.mail import send_mail
from .models import Book, Order, OrderItem
from django.conf import settings
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from .forms import CustomUserCreationForm  # Import your custom form

# Home Page (Multipage with About & Contact)
def home(request):
    return render(request, 'store/home.html')

# About Page
def about(request):
    return render(request, 'store/about.html')


# View Cart
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0

    for book_id, quantity in cart.items():
        book = get_object_or_404(Book, id=book_id)
        cart_items.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'price': book.price,
            'image': book.image.url if book.image else 'images/default_book.jpg',
            'quantity': quantity,
            'total_price': book.price * quantity,
        })
        total_price += book.price * quantity

    return render(request, 'store/cart.html', {'cart_items': cart_items, 'total_price': total_price})


# Add to Cart
def add_to_cart(request, book_id):
    cart = request.session.get('cart', {})
    cart[str(book_id)] = cart.get(str(book_id), 0) + 1
    request.session['cart'] = cart
    request.session.modified = True
    messages.success(request, "Book successfully added to the cart!")
    return redirect('all_books')


# Remove from Cart
def remove_from_cart(request, book_id):
    if request.method == "POST":
        cart = request.session.get('cart', {})
        book_id_str = str(book_id)
        if book_id_str in cart:
            del cart[book_id_str]
            request.session['cart'] = cart
            messages.success(request, "Item removed from cart.")
    return redirect('view_cart')


# Checkout
@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Your cart is empty!")
        return redirect('view_cart')

    cart_items = []
    total_price = 0

    for book_id, quantity in cart.items():
        book = get_object_or_404(Book, id=book_id)
        cart_items.append({
            'id': book.id,
            'title': book.title,
            'price': book.price,
            'quantity': quantity,
            'total_price': book.price * quantity,
        })
        total_price += book.price * quantity

    return render(request, 'store/checkout.html', {'cart_items': cart_items, 'total_price': total_price})


# Place Order & Send Confirmation Email
@login_required
def place_order(request):
    if request.method == 'POST':
        user = request.user
        name = request.POST.get('name', user.get_full_name() or user.username)
        email = request.POST.get('email', user.email)
        address = request.POST.get('address', '')
        phone = request.POST.get('phone', '')

        if not email:
            messages.error(request, "Email is required to place an order.")
            return redirect('checkout')

        # Get cart and calculate total price
        cart = request.session.get('cart', {})
        total_price = sum(Book.objects.get(id=book_id).price * quantity for book_id, quantity in cart.items())

        # Create order
        order = Order.objects.create(user=user, name=name, email=email, address=address, phone=phone, total_price=total_price)

        # Create Order Items
        for book_id, quantity in cart.items():
            book = get_object_or_404(Book, id=book_id)
            OrderItem.objects.create(order=order, book=book, quantity=quantity, price=book.price * quantity)

        # Send confirmation email after order is placed
        send_mail(
            subject="Order Confirmation",
            message=f"Dear {name},\n\nYour order (ID: {order.id}) has been placed successfully!\nTotal Amount: ${total_price}\n\nThank you for shopping with us!",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email],
            fail_silently=False,
            #
            # subject="Order Confirmation",
            # message=f"Dear {name},\n\nYour order (ID: {order.id}) has been placed successfully!\nTotal Amount: ${total_price}\n\nThank you for shopping with us!",
            # from_email=settings.DEFAULT_FROM_EMAIL,
            # recipient_list=[email],  # Sends email to the user entered email
            # fail_silently=False,
        )

        # Clear the cart session
        request.session['cart'] = {}

        # Success message (without mentioning email)
        messages.success(request, "Your order has been placed successfully.")

        # Redirect to "My Orders" page after successful order placement
        return redirect('order_success')  # Redirect to order history page

    return redirect('checkout')

# My Orders
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/my_orders.html', {'orders': orders})

# Order Success
@login_required
def order_success(request):
    return render(request, 'store/order_success.html')


# Cancel Order
@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != "Cancelled":
        order.status = "Cancelled"
        order.save()
        messages.success(request, "Your order has been cancelled successfully.")
    else:
        messages.warning(request, "This order is already cancelled.")

    return redirect('my_orders')


# All Books
@login_required
def all_books(request):
    books = Book.objects.all()
    return render(request, 'store/all_books.html', {'books': books})


# Categories
@login_required
def computer_books(request):
    books = Book.objects.filter(category='Computer')
    return render(request, 'store/computer.html', {'books': books})

@login_required
def science_books(request):
    books = Book.objects.filter(category='Science')
    return render(request, 'store/science.html', {'books': books})

@login_required
def banking_books(request):
    books = Book.objects.filter(category='Banking')
    return render(request, 'store/banking.html', {'books': books})




# My Account
@login_required
def my_account(request):
    if request.method == "POST":
        # Update username and email
        username = request.POST.get("username")
        email = request.POST.get("email")

        request.user.username = username
        request.user.email = email
        request.user.save()
        messages.success(request, "Profile updated successfully!")

        return redirect("my_account")

    return render(request, 'store/my_account.html', {'user': request.user})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep the user logged in after password change
            messages.success(request, "Your password was updated successfully!")
            return redirect("my_account")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'store/change_password.html', {'form': form})



# Logout
def user_logout(request):
    logout(request)
    return redirect('login')


# Signup
def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)  # Use the custom form
        if form.is_valid():
            # The form is valid, so save the user
            user = form.save()
            login(request, user)  # Log the user in immediately after signup
            return redirect('my_account')  # Redirect to account page after signup
        else:
            # Handle the form errors
            print(form.errors)  # Optionally print errors for debugging
    else:
        form = CustomUserCreationForm()  # Initialize the form if it's a GET request

    return render(request, 'registration/signup.html', {'form': form})  # Pass the form to the template