from urllib import request

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Notification, User, Group, GroupMember, Post, Comment, Like, JoinRequest
from .forms import UserRegistrationForm, PostForm, CommentForm, GroupForm, ProfileEditForm


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Бүртгэл амжилттай үүслээ!')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Нэр эсвэл нууц үг буруу байна.')
    return render(request, 'auth/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    my_groups = GroupMember.objects.filter(user=request.user).values_list('group', flat=True)
    posts = Post.objects.filter(group__in=my_groups).order_by('-created_at')
    return render(request, 'home.html', {'posts': posts})


@login_required
def search(request):
    query = request.GET.get('q', '').strip()
    posts = Post.objects.none()
    groups = Group.objects.none()
    users = User.objects.none()
    if query:
        posts = Post.objects.filter(content__icontains=query).order_by('-created_at')
        groups = Group.objects.filter(name__icontains=query)
        users = User.objects.filter(username__icontains=query)
    return render(request, 'search.html', {
        'query': query,
        'posts': posts,
        'groups': groups,
        'users': users,
    })


@login_required
def group_list(request):
    groups = Group.objects.all()

    for group in groups:
        group.membership = GroupMember.objects.filter(
            user = request.user,
            group = group
        ).first()

        group.join_request = JoinRequest.objects.filter(
            user = request.user,
            group = group
        ).first()

    return render(request, 'group/list.html', { 'groups': groups})


@login_required
def group_create(request):
    if request.method == 'POST':
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.save(commit=False)
            group.creator = request.user
            group.save()
            GroupMember.objects.create(user=request.user, group=group, role='admin')
            messages.success(request, 'Групп амжилттай үүслээ!')
            return redirect('group_detail', pk=group.pk)
    else:
        form = GroupForm()
    return render(request, 'group/create.html', {'form': form})


@login_required
def group_detail(request, pk):
    group = get_object_or_404(Group, pk=pk)
    posts = Post.objects.filter(group=group)
    members = GroupMember.objects.filter(group=group)
    is_member = GroupMember.objects.filter(user=request.user, group=group).exists()
    membership = GroupMember.objects.filter(user=request.user, group=group).first()
    return render(request, 'group/detail.html', {
        'group': group,
        'posts': posts,
        'members': members,
        'is_member': is_member,
        'membership': membership
    })


@login_required
def group_join(request, pk):
    group = get_object_or_404(Group, pk=pk)
    if group.is_private:
        JoinRequest.objects.get_or_create(user=request.user, group=group)
        Notification.objects.create(
            recipient=group.creator,
            sender=request.user,
            notification_type='join_request',
            group=group,
            message=f'{request.user.username} группт нэгдэх хүсэлт илгээсэн байна.'
        )
        messages.info(request, f'{group.name} группт нэгдэх хүсэлт илгээгдлээ. Группийн админ хүлээн авсны дараа нэгдэнэ.')
    else:
        GroupMember.objects.get_or_create(user=request.user, group=group, defaults={'role': 'member'})
        messages.success(request, f'{group.name} группт нэгдлээ.')
    return redirect('group_detail', pk=pk)

@login_required
def group_leave(request, pk):
    group = get_object_or_404(Group, pk=pk)
    GroupMember.objects.filter(user=request.user, group=group).delete()
    messages.info(request, f'{group.name} группээс гарлаа.')
    return redirect('group_list')

@login_required
def group_delete(request, pk):
    group = get_object_or_404(Group, pk=pk)
    if group.creator == request.user:
        group.delete()
        messages.success(request, 'Групп устгагдлаа.')
        return redirect('group_list')
    messages.error(request, 'Зөвхөн группийн үүсгэн байгуулагч устгаж болно.')
    return redirect('group_detail', pk=pk)

@login_required
def post_create(request, group_pk):
    group = get_object_or_404(Group, pk=group_pk)
    if not GroupMember.objects.filter(user=request.user, group=group).exists():
        messages.error(request, 'Эхлээд группт нэгдэнэ үү.')
        return redirect('group_detail', pk=group_pk)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.group = group
            post.save()
            return redirect('group_detail', pk=group_pk)
    else:
        form = PostForm()
    return render(request, 'post/create.html', {'form': form, 'group': group})


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author == request.user:
        group_pk = post.group.pk
        post.delete()
        messages.success(request, 'Post устгагдлаа.')
        return redirect('group_detail', pk=group_pk)
    messages.error(request, 'Зөвхөн өөрийн Post-ыг устгаж болно.')
    return redirect('home')


@login_required
def comment_create(request, post_pk):
    post = get_object_or_404(Post, pk=post_pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
        Notification.objects.create(
            recipient=post.author,
            sender=request.user,
            notification_type='comment',
            post=post,
            comment=comment,
            message=f'{request.user.username} таны Post-д сэтгэгдэл бичсэн байна.'
        )
    return redirect('group_detail', pk=post.group.pk)


@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author == request.user:
        post_group_pk = comment.post.group.pk
        comment.delete()
        return redirect('group_detail', pk=post_group_pk)
    return redirect('home')


@login_required
def like_toggle(request, post_pk):
    post = get_object_or_404(Post, pk=post_pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    Notification.objects.create(
        recipient=post.author,  
        sender=request.user,
        notification_type='like',
        post=post,
        message=f'{request.user.username} таны Post-ыг лайкласан байна.'
    )
    if not created:
        like.delete()
    return redirect('group_detail', pk=post.group.pk)


@login_required
def comment_update(request,pk):
    comment = get_object_or_404(Comment,pk=pk)
    if comment.author != request.user:
        messages.error(request, 'Зөвхөн өөрийн сэтгэгдлийг засварлаж болно.')
        return redirect('home')
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('group_detail', pk=comment.post.group.pk)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'comment/update.html', {'form': form, 'comment': comment})

@login_required 
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        messages.error(request, 'Зөвхөн өөрийн Post-ыг засварлаж болно.')
        return redirect('home')
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('group_detail', pk=post.group.pk)
    else:
        form = PostForm(instance=post)
    return render(request, 'post/update.html', {'form': form, 'post': post})

@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile_user).order_by('-created_at')
    groups = GroupMember.objects.filter(user=profile_user)
    is_own_profile = (request.user == profile_user)
    return render(request, 'profile/detail.html', {
        'profile_user': profile_user, 
        'posts': posts,
        'groups': groups, 
        'is_own_profile': is_own_profile})

@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user) 
        if form.is_valid():
            form.save()
            messages.success(request, 'Профайл амжилттай шинэчлэгдлээ!')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'profile/edit.html', {'form': form})

@login_required
def notifications(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')

    for n in notifications:
        print(n.notification_type, n.join_request)

    return render(request, 'notifications/list.html', {
        'notifications': notifications
    })

@login_required
def notification_mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notifications')

@login_required
def notification_redirect(request,id):
    notification = get_object_or_404(Notification,id=id)

    if notification.notification_type in ['like','comment']:
        return redirect(f"/post/{notification.post.id}/")
    
    elif notification.notification_type == 'join_request':
        return redirect(f"/notifications/")
    
    return redirect("/")

@login_required
def post_detail(request,id):
    post = get_object_or_404(Post,id=id)
    return render(request,'post/detail.html',{'post':post})

@login_required
def accept_join_request(request, id):
    notification = get_object_or_404(Notification, id=id)

    join_request = get_object_or_404(
        JoinRequest,
        user=notification.sender,
        group=notification.group
    )

    GroupMember.objects.create(
        user=join_request.user,
        group=join_request.group,
        role='member'
    )

    join_request.delete()
    notification.delete()

    return redirect('notifications')

@login_required
def decline_join_request(request, id):
    notification = get_object_or_404(Notification, id=id)

    JoinRequest.objects.filter(
        user=notification.sender,
        group=notification.group
    ).delete()

    notification.delete()

    return redirect('notifications')

@login_required
@login_required
def cancel_join_request(request, pk):
    if request.method == "POST":
        JoinRequest.objects.filter(
            user=request.user,
            group_id=pk
        ).delete()

    return redirect('group_list')