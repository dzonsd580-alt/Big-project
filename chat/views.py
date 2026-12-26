from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from .models import Message
from listings.models import Listing

@login_required
def message_send_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == 'POST' and listing.owner != request.user:
        text = request.POST.get('text', '').strip()
        if text:
            Message.objects.create(
                listing=listing,
                sender=request.user,
                receiver=listing.owner,
                text=text
            )
    return redirect('listing-detail', pk=listing.pk)


@login_required
def inbox_view(request):
    box = request.GET.get('box', 'received')
    if box == 'sent':
        messages_list = Message.objects.filter(sender=request.user).select_related('sender', 'receiver', 'listing').order_by('-created_at')
    else:
        box = 'received'
        messages_list = Message.objects.filter(receiver=request.user).select_related('sender', 'receiver', 'listing').order_by('-created_at')

    return render(request, 'chat/inbox.html', {'messages_list': messages_list, 'box': box})


@login_required
def message_detail_view(request, pk):
    msg = get_object_or_404(Message.objects.select_related('sender', 'receiver', 'listing'), pk=pk)

   
    if request.user != msg.sender and request.user != msg.receiver:
        raise Http404()


    if request.user == msg.receiver and not msg.is_read:
        msg.is_read = True
        msg.save(update_fields=['is_read'])

   
    if request.method == 'POST':
        reply_text = request.POST.get('text', '').strip()
        if reply_text:
            other_user = msg.sender if request.user == msg.receiver else msg.receiver
            Message.objects.create(
                listing=msg.listing,
                sender=request.user,
                receiver=other_user,
                text=reply_text
            )
            return redirect('inbox')

    return render(request, 'chat/message_detail.html', {'msg': msg})
