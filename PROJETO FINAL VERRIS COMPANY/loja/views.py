from decimal import Decimal
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Produto, Pedido, ItemPedido


# ==========================================
# FAVORITOS
# ==========================================

def obter_favoritos(request):
    favoritos = request.session.get('favoritos', [])

    try:
        return [int(produto_id) for produto_id in favoritos]
    except (TypeError, ValueError):
        return []


@require_POST
def alternar_favorito(request, produto_id):
    produto = get_object_or_404(
        Produto,
        id=produto_id,
        disponivel=True
    )

    favoritos = obter_favoritos(request)

    if produto.id in favoritos:
        favoritos.remove(produto.id)
        messages.success(request, 'Produto removido dos favoritos.')
    else:
        favoritos.append(produto.id)
        messages.success(request, 'Produto adicionado aos favoritos.')

    request.session['favoritos'] = favoritos
    request.session.modified = True

    destino = request.POST.get('next', 'produtos-list')

    if destino == 'favoritos':
        return redirect('pagina', nome='favoritos')

    return redirect('produtos-list')


# ==========================================
# AUTENTICAÇÃO: CADASTRO, LOGIN E LOGOUT
# ==========================================

def cadastro(request):
    if request.user.is_authenticated:
        return redirect('perfil')

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        senha = request.POST.get('senha', '')
        confirmar_senha = request.POST.get('confirmar_senha', '')

        if not nome or not username or not email or not senha:
            messages.error(request, 'Preenche todos os campos.')

        elif senha != confirmar_senha:
            messages.error(request, 'As senhas não coincidem.')

        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, 'Esse nome de usuário já está em uso.')

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Já existe uma conta com esse e-mail.')

        else:
            try:
                validate_password(senha)
            except ValidationError as erro:
                for mensagem in erro.messages:
                    messages.error(request, mensagem)
            else:
                partes_nome = nome.split(maxsplit=1)
                primeiro_nome = partes_nome[0]
                sobrenome = partes_nome[1] if len(partes_nome) > 1 else ''

                usuario = User.objects.create_user(
                    username=username,
                    email=email,
                    password=senha,
                    first_name=primeiro_nome,
                    last_name=sobrenome
                )

                login(request, usuario)
                messages.success(
                    request,
                    'Conta criada com sucesso. Bem-vindo à Verris Company!'
                )
                return redirect('perfil')

    return render(request, 'cadastro-bs.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('perfil')

    proxima_pagina = request.GET.get('next') or request.POST.get('next', '')

    if request.method == 'POST':
        identificador = request.POST.get('username', '').strip()
        senha = request.POST.get('senha', '')

        username = identificador

        if '@' in identificador:
            usuario = User.objects.filter(
                email__iexact=identificador
            ).first()

            username = usuario.username if usuario else identificador

        usuario = authenticate(
            request,
            username=username,
            password=senha
        )

        if usuario is not None:
            login(request, usuario)

            if proxima_pagina and url_has_allowed_host_and_scheme(
                proxima_pagina,
                allowed_hosts={request.get_host()}
            ):
                return redirect(proxima_pagina)

            messages.success(request, 'Login realizado com sucesso.')
            return redirect('perfil')

        messages.error(request, 'Usuário/e-mail ou senha incorretos.')

    return render(request, 'login.html', {
        'next': proxima_pagina
    })


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'Você saiu da sua conta.')
    return redirect('home')


# ==========================================
# PERFIL E EDIÇÃO DE DADOS
# ==========================================

def perfil(request):
    if not request.user.is_authenticated:
        if request.method == 'POST':
            return redirect('login')

        return render(request, 'perfil.html')

    usuario = request.user

    if request.method == 'POST':
        acao = request.POST.get('acao')

        # ----------------------------------
        # ATUALIZAR DADOS PESSOAIS
        # ----------------------------------

        if acao == 'atualizar_dados':
            primeiro_nome = request.POST.get('first_name', '').strip()
            sobrenome = request.POST.get('last_name', '').strip()
            email = request.POST.get('email', '').strip().lower()

            if not primeiro_nome or not email:
                messages.error(
                    request,
                    'Preenche o nome e o e-mail.'
                )

            elif User.objects.filter(
                email__iexact=email
            ).exclude(id=usuario.id).exists():
                messages.error(
                    request,
                    'Esse e-mail já está sendo utilizado por outra conta.'
                )

            else:
                usuario.first_name = primeiro_nome
                usuario.last_name = sobrenome
                usuario.email = email
                usuario.save()

                messages.success(
                    request,
                    'Os teus dados foram atualizados com sucesso.'
                )

        # ----------------------------------
        # ALTERAR SENHA
        # ----------------------------------

        elif acao == 'alterar_senha':
            senha_atual = request.POST.get('senha_atual', '')
            nova_senha = request.POST.get('nova_senha', '')
            confirmar_senha = request.POST.get(
                'confirmar_nova_senha',
                ''
            )

            if not senha_atual or not nova_senha or not confirmar_senha:
                messages.error(
                    request,
                    'Preenche todos os campos da alteração de senha.'
                )

            elif not usuario.check_password(senha_atual):
                messages.error(
                    request,
                    'A senha atual está incorreta.'
                )

            elif nova_senha != confirmar_senha:
                messages.error(
                    request,
                    'A nova senha e a confirmação não coincidem.'
                )

            else:
                try:
                    validate_password(nova_senha, usuario)

                except ValidationError as erro:
                    for mensagem in erro.messages:
                        messages.error(request, mensagem)

                else:
                    usuario.set_password(nova_senha)
                    usuario.save()

                    update_session_auth_hash(request, usuario)

                    messages.success(
                        request,
                        'Senha alterada com sucesso.'
                    )

        return redirect('perfil')

    return render(request, 'perfil.html')


# ==========================================
# PÁGINA INICIAL
# ==========================================

def home(request):
    produtos = Produto.objects.filter(disponivel=True)[:8]

    return render(request, 'index.html', {
        'produtos': produtos,
        'favoritos_ids': obter_favoritos(request)
    })


# ==========================================
# PRODUTOS
# ==========================================

def produto(request):
    produtos = Produto.objects.filter(disponivel=True)

    return render(request, 'produtos-list.html', {
        'produtos': produtos,
        'favoritos_ids': obter_favoritos(request)
    })


def detalhe_produto(request, produto_id):
    produto = get_object_or_404(
        Produto,
        id=produto_id,
        disponivel=True
    )

    return render(request, 'produto.html', {
        'produto': produto,
        'tamanhos': produto.lista_tamanhos(),
        'favoritos_ids': obter_favoritos(request)
    })


# ==========================================
# CARRINHO
# ==========================================

def montar_itens_carrinho(request):
    carrinho_sessao = request.session.get('carrinho', {})

    produtos_carrinho = []
    total = Decimal('0.00')
    quantidade_total = 0

    for chave, quantidade in carrinho_sessao.items():
        try:
            produto_id, tamanho = chave.split(':', 1)
            quantidade = max(1, int(quantidade))
        except (ValueError, TypeError):
            continue

        produto = Produto.objects.filter(
            id=produto_id,
            disponivel=True
        ).first()

        if produto is None:
            continue

        subtotal = produto.preco * quantidade

        produtos_carrinho.append({
            'produto': produto,
            'tamanho': tamanho,
            'quantidade': quantidade,
            'subtotal': subtotal,
            'chave': chave
        })

        total += subtotal
        quantidade_total += quantidade

    return produtos_carrinho, total, quantidade_total


@require_POST
def adicionar_carrinho(request, produto_id):
    produto = get_object_or_404(
        Produto,
        id=produto_id,
        disponivel=True
    )

    tamanho = request.POST.get('tamanho', '').strip()

    if tamanho not in produto.lista_tamanhos():
        messages.error(request, 'Seleciona um tamanho válido.')
        return redirect('detalhe_produto', produto_id=produto.id)

    try:
        quantidade = int(request.POST.get('quantidade', 1))
    except (TypeError, ValueError):
        quantidade = 1

    quantidade = max(1, quantidade)

    carrinho = request.session.get('carrinho', {})
    chave = f'{produto.id}:{tamanho}'

    carrinho[chave] = carrinho.get(chave, 0) + quantidade

    request.session['carrinho'] = carrinho
    request.session.modified = True

    return redirect('carrinho')


def carrinho(request):
    produtos_carrinho, total, quantidade_total = montar_itens_carrinho(request)

    return render(request, 'carrinho.html', {
        'produtos_carrinho': produtos_carrinho,
        'total': total,
        'quantidade_total': quantidade_total
    })


@require_POST
def atualizar_quantidade(request, chave):
    carrinho = request.session.get('carrinho', {})

    if chave in carrinho:
        try:
            quantidade = int(request.POST.get('quantidade', 1))
        except (TypeError, ValueError):
            quantidade = 1

        if quantidade <= 0:
            del carrinho[chave]
        else:
            carrinho[chave] = quantidade

        request.session['carrinho'] = carrinho
        request.session.modified = True

    return redirect('carrinho')


@require_POST
def remover_do_carrinho(request, chave):
    carrinho = request.session.get('carrinho', {})

    carrinho.pop(chave, None)

    request.session['carrinho'] = carrinho
    request.session.modified = True

    return redirect('carrinho')


@require_POST
def limpar_carrinho(request):
    request.session['carrinho'] = {}
    request.session.modified = True

    return redirect('carrinho')


# ==========================================
# CHECKOUT E HISTÓRICO DE PEDIDOS
# ==========================================

@login_required(login_url='login')
def checkout(request):
    produtos_carrinho, total, quantidade_total = montar_itens_carrinho(request)

    if not produtos_carrinho:
        messages.warning(request, 'Seu carrinho está vazio.')
        return redirect('carrinho')

    dados_formulario = {
        'nome_destinatario': request.user.get_full_name() or request.user.username,
        'telefone': '',
        'cep': '',
        'endereco': '',
        'numero': '',
        'complemento': '',
        'bairro': '',
        'cidade': '',
        'estado': '',
        'observacoes': '',
    }

    if request.method == 'POST':
        for campo in dados_formulario:
            dados_formulario[campo] = request.POST.get(campo, '').strip()

        dados_formulario['estado'] = dados_formulario['estado'].upper()

        campos_obrigatorios = [
            'nome_destinatario',
            'telefone',
            'cep',
            'endereco',
            'numero',
            'bairro',
            'cidade',
            'estado',
        ]

        if any(not dados_formulario[campo] for campo in campos_obrigatorios):
            messages.error(
                request,
                'Preencha todos os campos obrigatórios do endereço de entrega.'
            )
        elif len(dados_formulario['estado']) != 2:
            messages.error(
                request,
                'Informe a sigla do estado com 2 letras (ex.: RJ, SP).'
            )
        else:
            with transaction.atomic():
                pedido = Pedido.objects.create(
                    usuario=request.user,
                    nome_destinatario=dados_formulario['nome_destinatario'],
                    telefone=dados_formulario['telefone'],
                    cep=dados_formulario['cep'],
                    endereco=dados_formulario['endereco'],
                    numero=dados_formulario['numero'],
                    complemento=dados_formulario['complemento'],
                    bairro=dados_formulario['bairro'],
                    cidade=dados_formulario['cidade'],
                    estado=dados_formulario['estado'],
                    valor_total=total,
                    observacoes=dados_formulario['observacoes'],
                )

                for item in produtos_carrinho:
                    ItemPedido.objects.create(
                        pedido=pedido,
                        produto=item['produto'],
                        nome_produto=item['produto'].nome,
                        tamanho=item['tamanho'],
                        quantidade=item['quantidade'],
                        preco_unitario=item['produto'].preco,
                        subtotal=item['subtotal'],
                    )

            request.session['carrinho'] = {}
            request.session.modified = True

            messages.success(
                request,
                f'Pedido #{pedido.id} realizado com sucesso! Acompanhe o status abaixo.'
            )
            return redirect('meus_pedidos')

    return render(request, 'checkout.html', {
        'produtos_carrinho': produtos_carrinho,
        'total': total,
        'quantidade_total': quantidade_total,
        'dados': dados_formulario,
    })


@login_required(login_url='login')
def meus_pedidos(request):
    pedidos = Pedido.objects.filter(
        usuario=request.user
    ).prefetch_related('itens')

    return render(request, 'meus_pedidos.html', {
        'pedidos': pedidos
    })


# ==========================================
# DEMAIS PÁGINAS
# ==========================================

def pagina(request, nome):
    paginas = {
        'favoritos': 'favoritos.html',
        'promocoes': 'promocoes.html',
        'sobre': 'sobre.html',
        'blog': 'blog.html',
        'contato': 'contato.html',
        'suporte': 'suporte.html',
        'termos': 'termos.html',
        'privacidade': 'privacidade.html',
        'trabalhe_conosco': 'trabalhe_conosco-bs.html',
    }

    if nome == 'cadastro':
        return redirect('cadastro')

    if nome == 'perfil':
        return redirect('perfil')

    if nome == 'login':
        return redirect('login')

    template = paginas.get(nome)

    if not template:
        return redirect('home')

    contexto = {}

    if nome == 'promocoes':
        contexto['produtos'] = Produto.objects.filter(disponivel=True)

    if nome == 'favoritos':
        favoritos_ids = obter_favoritos(request)

        produtos_favoritos = Produto.objects.filter(
            id__in=favoritos_ids,
            disponivel=True
        )

        produtos_por_id = {
            produto.id: produto
            for produto in produtos_favoritos
        }

        contexto['produtos'] = [
            produtos_por_id[produto_id]
            for produto_id in favoritos_ids
            if produto_id in produtos_por_id
        ]

        contexto['favoritos_ids'] = favoritos_ids

    return render(request, template, contexto)