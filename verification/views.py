import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib.auth import login, get_user_model, authenticate, logout
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Avg, Count
from .models import Emailcode, Review
from .froms import Registration, ProfileEditForm, ReviewForm
from listings.models import Listing, Favorite

User = get_user_model()

def register(request):
    if request.method == 'POST':
        form = Registration(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.is_active = False
            user.save()

            code = str(secrets.randbelow(900000) + 100000)
            Emailcode.objects.create(user=user, code=code)

            send_mail(
                subject='Confirm code Bazaar',
                message=f'Your verify code {code}',
                from_email=None,
                recipient_list=[user.email],
            )
            return redirect('verify-code', pk=user.pk)
    else:
        form = Registration()
    return render(request, 'verification/register.html', {'form': form})

def verify_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    error = None

    if request.method == 'POST':
        code_input = request.POST.get('code', '').strip()
        email_code = Emailcode.objects.filter(user=user).last()

        if email_code and code_input == email_code.code:
            user.is_active = True
            user.save()
            email_code.delete()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('home')
        else:
            error = 'Wrong code, try again.'

    return render(request, 'verification/verify_code.html', {'user_obj': user, 'error': error})

def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk)

    Emailcode.objects.filter(user=user).delete()
    code = str(secrets.randbelow(900000) + 100000)
    Emailcode.objects.create(user=user, code=code)

    send_mail(
        subject='Bazaar verify code',
        message=f'This is your resent verify code: {code}',
        from_email=None,
        recipient_list=[user.email],
    )

    return redirect('verify-code', pk=user.pk)

def login_(request):
    error = None
    if request.method == 'POST':
        login_input = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=login_input, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = 'Invalid email/username or password, or account is not verified.'

    return render(request, 'verification/login.html', {'error': error})

def logout_(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')

def reset_password(request):
    error = None
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user = User.objects.filter(email__iexact=email, is_active=True).first()

        if not user:
            error = 'No active user found with this email.'
        else:
            Emailcode.objects.filter(user=user).delete()
            code = str(secrets.randbelow(900000) + 100000)
            Emailcode.objects.create(user=user, code=code)

            send_mail(
                subject='Code for reset password',
                message=f'Here is your code: {code}',
                from_email=None,
                recipient_list=[user.email],
            )
            return redirect('password-reset-confirm', pk=user.pk)

    return render(request, 'verification/reset_password.html', {'error': error})

def password_confirm(request, pk):
    user = get_object_or_404(User, pk=pk)
    errors = []

    if request.method == 'POST':
        code_input = request.POST.get('code', '').strip()
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        email_code = Emailcode.objects.filter(user=user).last()

        if not email_code or code_input != email_code.code:
            errors.append('Wrong verification code.')

        if new_password != confirm_password:
            errors.append('Passwords do not match.')

        if not errors:
            try:
                validate_password(new_password, user=user)
            except Exception as e:
                errors.extend(e.messages)

        if not errors:
            user.set_password(new_password)
            user.save()
            email_code.delete()
            return redirect('login')

    return render(request, 'verification/password_confirm.html', {'user_obj': user, 'errors': errors})


@permission_required
@login_required
def profile_view(request):
    my_listings = Listing.objects.filter(owner=request.user)
    listings_count = my_listings.count()
    sold_count = my_listings.filter(is_sold=True).count()
    favorites_count = Favorite.objects.filter(user=request.user).count()
    avg_rating = Review.objects.filter(seller=request.user).aggregate(avg=Avg('rating'))['avg']

    context = {
        'listings_count': listings_count,
        'sold_count': sold_count,
        'favorites_count': favorites_count,
        'avg_rating': avg_rating,
    }
    return render(request, 'verification/profile.html', context)
@permission_required
@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'verification/profile_edit.html', {'form': form})

def seller_detail_view(request, pk):
    seller = get_object_or_404(User, pk=pk)
    
    active_listings = Listing.objects.filter(owner=seller, is_sold=False).select_related('category').order_by('-created_at')
    sold_count = Listing.objects.filter(owner=seller, is_sold=True).count()
    
    reviews = Review.objects.filter(seller=seller).select_related('author').order_by('-created_at')
    rating_stats = reviews.aggregate(avg_rating=Avg('rating'), total_reviews=Count('id'))

    can_review = False
    if request.user.is_authenticated and request.user != seller:
        already_reviewed = Review.objects.filter(seller=seller, author=request.user).exists()
        if not already_reviewed:
            can_review = True

    form = ReviewForm()
    context = {
        'seller': seller,
        'active_listings': active_listings,
        'sold_count': sold_count,
        'reviews': reviews,
        'rating_stats': rating_stats,
        'can_review': can_review,
        'form': form,
    }
    return render(request, 'verification/seller_detail.html', context)

@login_required
def review_create_view(request, pk):
    seller = get_object_or_404(User, pk=pk)
    if request.method == 'POST' and request.user != seller:
        if not Review.objects.filter(seller=seller, author=request.user).exists():
            form = ReviewForm(request.POST)
            if form.is_valid():
                review = form.save(commit=False)
                review.seller = seller
                review.author = request.user
                review.save()
    return redirect('seller-detail', pk=seller.pk)

@login_required
def review_delete_view(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)
    seller_pk = review.seller.pk
    if request.method == 'POST':
        review.delete()
    return redirect('seller-detail', pk=seller_pk)
