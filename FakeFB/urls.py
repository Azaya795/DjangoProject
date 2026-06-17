
from django.urls import path

from FakeFB import views

urlpatterns = [
    path('register/',views.register,name = 'register'),
    path('login/',views.login_view,name = 'login'),
    path('logout/',views.logout_view,name = 'logout'),
    path('search/', views.search, name='search'),

    path('',views.home,name = 'home'),

    path('groups/', views.group_list, name='group_list'),
    path('groups/create/', views.group_create, name='group_create'),
    path('groups/<int:pk>/', views.group_detail, name='group_detail'),
    path('groups/<int:pk>/join/', views.group_join, name='group_join'),
    path('groups/<int:pk>/leave/', views.group_leave, name='group_leave'),
    path('groups/<int:pk>/delete/', views.group_delete, name='group_delete'),
    path('groups/<int:pk>/cancel-request/', views.cancel_join_request,name='cancel_join_request'),

    path('groups/<int:group_pk>/post/', views.post_create, name='post_create'),
    path('post/<int:pk>/delete/', views.post_delete, name='post_delete'),
    path('post/<int:pk>/update/', views.post_update, name='post_update'),
    path('post/<int:id>/',views.post_detail,name='post_detail'),
    
    path('post/<int:post_pk>/comment/', views.comment_create, name='comment_create'),
    path('comment/<int:pk>/delete/', views.comment_delete, name='comment_delete'),


    path('post/<int:post_pk>/like/', views.like_toggle, name='like_toggle'),
    path('comment/<int:pk>/update/', views.comment_update, name='comment_update'),
    
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<str:username>/', views.profile, name='profile'),

    path('notifications/', views.notifications, name='notifications'),
    path('notifications/<int:pk>/mark_read/', views.notification_mark_read, name='notification_mark_read'),
    path('notification/<int:id>/',views.notification_redirect, name='notification_redirect'),

    path('join-request/<int:id>/accept/', views.accept_join_request, name='accept_join_request'),
    path('join-request/<int:id>/decline/', views.decline_join_request, name='decline_join_request'),
]   