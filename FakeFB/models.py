
from django.db import models 
from django.contrib.auth.models import AbstractUser  

class User(AbstractUser):
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    groups = models.ManyToManyField(
        'auth.Group', 
        related_name='fakefb_users',      
        blank=True,)
    user_permissions = models.ManyToManyField(
        'auth.Permission',  
        related_name='fakefb_users',      
        blank=True,)

    def __str__(self):
        return self.username
    
class Group(models.Model):
    name = models.CharField(max_length=100,unique=True)
    description = models.TextField(blank=True)
    creator = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='created_groups')
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name

class GroupMember(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('member', 'Member'),
    ]
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='group_memberships')
    group = models.ForeignKey(
        Group, 
        on_delete=models.CASCADE,
        related_name='members')
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='member')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'group')

    def __str__(self):
        return f"{self.user.username} in {self.group.name}"

class Post(models.Model):
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='posts')
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField()
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Post by {self.author.username} in {self.group.name[:100]}"

    def like_count(self):
        return self.likes.count()

    def comment_count(self):
        return self.comments.count()
        
class Comment(models.Model):
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='comments')
    post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE, 
        related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.id}"
        
class Like(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='likes')
    post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE, 
        related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('user', 'post')

    def __str__(self):
        return f"{self.user.username} likes Post {self.post.id}"  

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('join_request', 'Join Request'),
    ]
    recipient = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='notifications')
    sender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='sent_notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True
    )
    join_request = models.ForeignKey(
    'JoinRequest',
    on_delete=models.CASCADE,
    null=True,
    blank=True,
    related_name='notifications'
)
    message = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Notification for {self.recipient.username} from {self.sender.username} - {self.notification_type}"

class JoinRequest(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='join_requests')
    group = models.ForeignKey(
        Group, 
        on_delete=models.CASCADE, 
        related_name='join_requests')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'group')

    def __str__(self):
        return f"{self.user.username} requests to join {self.group.name}"