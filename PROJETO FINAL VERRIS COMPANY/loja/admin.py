from django.contrib import admin
from .models import Produto, Pedido, ItemPedido


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'categoria',
        'preco',
        'tamanhos',
        'disponivel',
    )

    list_editable = (
        'preco',
        'disponivel',
    )

    list_filter = (
        'categoria',
        'disponivel',
    )

    search_fields = (
        'nome',
        'categoria',
    )


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = (
        'produto',
        'nome_produto',
        'tamanho',
        'quantidade',
        'preco_unitario',
        'subtotal',
    )
    can_delete = False


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'usuario',
        'nome_destinatario',
        'cidade',
        'estado',
        'valor_total',
        'status',
        'criado_em',
    )

    list_editable = (
        'status',
    )

    list_filter = (
        'status',
        'criado_em',
        'estado',
    )

    search_fields = (
        'id',
        'usuario__username',
        'usuario__email',
        'nome_destinatario',
        'cep',
    )

    readonly_fields = (
        'usuario',
        'valor_total',
        'criado_em',
        'atualizado_em',
    )

    inlines = [ItemPedidoInline]