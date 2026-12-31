
from django.urls import path
from .views import CustomerRegistrationView
from .views import (
    CustomerRegistrationView,
    OwnerRegistrationView,
    EMSLoginView,
    LogoutView,
)



from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [

    path(
        'register/customer/',
        CustomerRegistrationView.as_view(),
        name='customer-register'
    ),

    path(
        'register/owner/',
        OwnerRegistrationView.as_view(),
        name='owner-register'
    ),

    path(
        'login/',
        EMSLoginView.as_view(),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),
    path(
    'token/refresh/',
    TokenRefreshView.as_view(),
    name='token-refresh'
),
]