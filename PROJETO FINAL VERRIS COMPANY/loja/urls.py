from django.urls import path
from . import views


urlpatterns = [
    # Páginas principais
    path('', views.home, name='home'),

    path('produtos-list/', views.produto, name='produtos-list'),

    path(
        'produto/<int:produto_id>/',
        views.detalhe_produto,
        name='detalhe_produto'
    ),

    # Cadastro, login, logout e perfil
    path('cadastro/', views.cadastro, name='cadastro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('perfil/', views.perfil, name='perfil'),

    # Favoritos
    path(
        'favorito/<int:produto_id>/alternar/',
        views.alternar_favorito,
        name='alternar_favorito'
    ),

    # Carrinho
    path(
        'adicionar-carrinho/<int:produto_id>/',
        views.adicionar_carrinho,
        name='adicionar_carrinho'
    ),
    path('carrinho/', views.carrinho, name='carrinho'),
    path(
        'atualizar-quantidade/<str:chave>/',
        views.atualizar_quantidade,
        name='atualizar_quantidade'
    ),
    path(
        'remover-carrinho/<str:chave>/',
        views.remover_do_carrinho,
        name='remover_do_carrinho'
    ),
    path('limpar-carrinho/', views.limpar_carrinho, name='limpar_carrinho'),

    # Checkout e Pedidos
    path('checkout/', views.checkout, name='checkout'),
    path('meus-pedidos/', views.meus_pedidos, name='meus_pedidos'),

    # Demais páginas (deixar por último)
    path('<str:nome>/', views.pagina, name='pagina'),
]