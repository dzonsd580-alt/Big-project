from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Sum, Count, Q
from .models import Listing, Category, Favorite
from .forms import ListingForm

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
    return render(request, 'listings/listing_detail.html', context)


@login_required
def listing_create_view(request):
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            return redirect('listing-detail', pk=listing.pk)
    else:
        form = ListingForm()
    return render(request, 'listings/listing_form.html', {'form': form, 'is_edit': False})


@login_required
def listing_update_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            return redirect('listing-detail', pk=listing.pk)
    else:
        form = ListingForm(instance=listing)
    return render(request, 'listings/listing_form.html', {'form': form, 'is_edit': True, 'listing': listing})

@login_required
def listing_delete_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)
    if request.method == 'POST':
        listing.delete()
        return redirect('my-listings')
    return render(request, 'listings/listing_confirm_delete.html', {'listing': listing})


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
    return render(request, 'listings/my_listings.html', {'listings': listings, 'stats': stats})
