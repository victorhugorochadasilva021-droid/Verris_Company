from django.db import models


class Produto(models.Model):
    nome = models.CharField(max_length=150)
    categoria = models.CharField(max_length=100)
    descricao = models.TextField()
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    imagem_url = models.URLField(max_length=500)
    tamanhos = models.CharField(
        max_length=100,
        default="38,39,40,41,42,43,44"
    )
    disponivel = models.BooleanField(default=True)

    def __str__(self):
        return self.nome

    def lista_tamanhos(self):
        return [
            tamanho.strip()
            for tamanho in self.tamanhos.split(",")
            if tamanho.strip()
        ]