from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Avg, Sum, Min, Max, Count, Q
from .models import Listing, Category, Favorite
from .forms import Listingform
from verification.models import CITY_CHOICES

User = get_user_model()


def home_view(request):
    newest_listings = Listing.objects.filter(is_sold=False).select_related('category', 'owner').order_by('-created_at')[:8]
    popular_listings = Listing.objects.filter(is_sold=False).select_related('category', 'owner').order_by('-views')[:4]
    categories = Category.objects.annotate(listings_count=Count('listings', filter=Q(listings__is_sold=False)))

    context = {
        'newest_listings': newest_listings,
        'popular_listings': popular_listings,
        'categories': categories,
    }
    return render(request, 'listing/home.html', context)


def listing_detail_view(request, pk):
    listing = get_object_or_404(Listing.objects.select_related('category', 'owner'), pk=pk)

    listing.views += 1
    listing.save(update_fields=['views'])

    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(user=request.user, listing=listing).exists()

    seller_rating = listing.owner.reviews_received.aggregate(avg=Avg('rating'))['avg']
    other_listings = Listing.objects.filter(owner=listing.owner, is_sold=False).exclude(pk=listing.pk)[:4]

    context = {
        'listing': listing,
        'is_favorited': is_favorited,
        'seller_rating': seller_rating,
        'other_listings': other_listings,
    }
    return render(request, 'listing/listing_detail.html', context)


@login_required
def listing_create_view(request):
    if request.method == 'POST':
        form = Listingform(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            return redirect('listing-detail', pk=listing.pk)
    else:
        form = Listingform()
    return render(request, 'listing/listing_form.html', {'form': form, 'is_edit': False})


@login_required
def listing_update_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = Listingform(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            return redirect('listing-detail', pk=listing.pk)
    else:
        form = Listingform(instance=listing)
    return render(request, 'listing/listing_form.html', {'form': form, 'is_edit': True, 'listing': listing})


@login_required
def listing_delete_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    if request.method == 'POST':
        listing.delete()
        return redirect('my-listings')
    return render(request, 'listing/listing_confirm_delete.html', {'listing': listing})


@login_required
def listing_sold_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    if request.method == 'POST':
        listing.is_sold = not listing.is_sold
        listing.save(update_fields=['is_sold'])
    return redirect('listing-detail', pk=listing.pk)


@login_required
def my_listings_view(request):
    listings = Listing.objects.filter(owner=request.user).select_related('category').order_by('-created_at')
    stats = listings.aggregate(
        total=Count('id'),
        sold=Count('id', filter=Q(is_sold=True)),
        total_views=Sum('views'),
        avg_price=Avg('price'),
    )
    return render(request, 'listing/my_listings.html', {'listings': listings, 'stats': stats})


def listing_list_view(request):
    listings = Listing.objects.filter(is_sold=False).select_related('category', 'owner')

    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    city = request.GET.get('city', '')
    condition = request.GET.get('condition', '')
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    sort = request.GET.get('sort', 'newest')

    if q:
        listings = listings.filter(title__icontains=q)
    if category_id:
        listings = listings.filter(category_id=category_id)
    if city:
        listings = listings.filter(city=city)
    if condition:
        listings = listings.filter(condition=condition)
    if price_min:
        listings = listings.filter(price__gte=price_min)
    if price_max:
        listings = listings.filter(price__lte=price_max)

    if sort == 'cheapest':
        listings = listings.order_by('price')
    elif sort == 'expensive':
        listings = listings.order_by('-price')
    elif sort == 'views':
        listings = listings.order_by('-views')
    else:
        listings = listings.order_by('-created_at')

    stats = listings.aggregate(
        count=Count('id'),
        min_price=Min('price'),
        max_price=Max('price'),
        avg_price=Avg('price'),
    )

    context = {
        'listings': listings,
        'categories': Category.objects.all(),
        'cities': CITY_CHOICES,
        'stats': stats,
        'q': q,
        'selected_category': category_id,
        'selected_city': city,
        'selected_condition': condition,
        'price_min': price_min,
        'price_max': price_max,
        'sort': sort,
    }
    return render(request, 'listing/listing_list.html', context)


def categories_view(request):
    categories = Category.objects.annotate(
        listings_count=Count('listings', filter=Q(listings__is_sold=False)),
        avg_price=Avg('listings__price', filter=Q(listings__is_sold=False))
    )
    return render(request, 'listing/categories.html', {'categories': categories})


def category_detail_view(request, pk):
    category = get_object_or_404(Category, pk=pk)
    listings = category.listings.filter(is_sold=False).select_related('owner').order_by('-created_at')
    return render(request, 'listing/category_detail.html', {'category': category, 'listings': listings})


@login_required
def favorite_toggle_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == 'POST' and listing.owner != request.user:
        fav, created = Favorite.objects.get_or_create(user=request.user, listing=listing)
        if not created:
            fav.delete()
    return redirect('listing-detail', pk=listing.pk)


@login_required
def favorites_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('listing', 'listing__category').order_by('-created_at')
    return render(request, 'listing/favorites.html', {'favorites': favorites})


def stats_view(request):
    overall = Listing.objects.aggregate(
        total_listings=Count('id'),
        sold_listings=Count('id', filter=Q(is_sold=True)),
        avg_price=Avg('price'),
    )
    total_users = User.objects.count()

    categories_stats = Category.objects.annotate(
        listings_count=Count('listings'),
        avg_price=Avg('listings__price'),
    ).order_by('-listings_count')

    city_map = dict(CITY_CHOICES)
    raw_cities = Listing.objects.values('city').annotate(total=Count('id')).order_by('-total')
    cities_stats = [
        {'name': city_map.get(item['city'], item['city']), 'total': item['total']}
        for item in raw_cities
    ]

    top_sellers_listings = User.objects.annotate(
        listings_count=Count('listings')
    ).filter(listings_count__gt=0).order_by('-listings_count')[:5]

    top_sellers_rating = User.objects.annotate(
        avg_rating=Avg('reviews_received__rating'),
        reviews_count=Count('reviews_received')
    ).filter(reviews_count__gt=0).order_by('-avg_rating')[:5]

    top_viewed_listings = Listing.objects.select_related('category', 'owner').order_by('-views')[:5]

    context = {
        'overall': overall,
        'total_users': total_users,
        'categories_stats': categories_stats,
        'cities_stats': cities_stats,
        'top_sellers_listings': top_sellers_listings,
        'top_sellers_rating': top_sellers_rating,
        'top_viewed_listings': top_viewed_listings,
    }
    return render(request, 'listing/stats.html', context)
