from django.db import models
from django.utils import timezone
from datetime import timedelta

# --- Modelos do Sistema de Bilhetagem ---

class Municipio(models.Model):
    nome = models.CharField(max_length=120)
    uf = models.CharField(max_length=2)
    endereco_sede = models.CharField(max_length=200, blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nome} - {self.uf}"


class EmpresaTransporte(models.Model):
    razao_social = models.CharField(max_length=200)
    nome_fantasia = models.CharField(max_length=150, blank=True)
    cnpj = models.CharField(max_length=18, unique=True)
    endereco = models.CharField(max_length=200, blank=True)
    municipio = models.ForeignKey(Municipio, on_delete=models.PROTECT, related_name='empresas')

    def __str__(self):
        return self.nome_fantasia or self.razao_social


class Usuario(models.Model):
    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    cpf = models.CharField(max_length=14, unique=True, help_text='000.000.000-00')
    endereco = models.CharField(max_length=200, blank=True)
    saldo = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    data_cadastro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome


class TipoTicket(models.Model):
    TIPOS_CHOICES = [
        ('avulso', 'Avulso'),
        ('diario', 'Diário'),
        ('semanal', 'Semanal'),
        ('mensal', 'Mensal'),
        ('anual', 'Anual')
    ]
    
    nome = models.CharField(max_length=20, choices=TIPOS_CHOICES)
    descricao = models.TextField(blank=True)
    valor = models.DecimalField(max_digits=8, decimal_places=2)
    duracao_dias = models.PositiveSmallIntegerField()
    janela_integracao_minutos = models.PositiveSmallIntegerField(default=60)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.get_nome_display()


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('ativo', 'Ativo'),
        ('expirado', 'Expirado'),
        ('cancelado', 'Cancelado'),
        ('consumido', 'Consumido')
    ]
    
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name='tickets')
    tipo = models.ForeignKey(TipoTicket, on_delete=models.PROTECT, related_name='tickets')
    data_compra = models.DateTimeField(auto_now_add=True)
    valor_pago = models.DecimalField(max_digits=8, decimal_places=2)
    data_validade = models.DateTimeField(null=True, blank=True) # Permitir null inicialmente para o save calcular
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)

    def save(self, *args, **kwargs):
        # Regra 5: Calcular data_validade automaticamente na criação
        if not self.pk:  # Verifica se o objeto está sendo criado agora
            # Como data_compra usa auto_now_add, ela ainda não existe no objeto em memória
            # Usamos o tempo atual para o cálculo inicial
            data_base = timezone.now()
            self.data_validade = data_base + timedelta(days=self.tipo.duracao_dias)
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Ticket {self.id} - {self.usuario.nome}"


class Transporte(models.Model):
    TIPO_TRANSPORTE_CHOICES = [
        ('parada', 'Parada'),
        ('onibus', 'Ônibus'),
        ('trem', 'Trem')
    ]
    
    identificacao = models.CharField(max_length=50, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPO_TRANSPORTE_CHOICES)
    nome = models.CharField(max_length=150)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    empresa = models.ForeignKey(EmpresaTransporte, on_delete=models.PROTECT, related_name='transportes')
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.identificacao} - {self.nome}"


class Validador(models.Model):
    TIPO_VALIDACAO_CHOICES = [
        ('cartao', 'Cartão'),
        ('celular', 'Celular')
    ]
    
    codigo = models.CharField(max_length=50, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPO_VALIDACAO_CHOICES)
    transporte = models.ForeignKey(
        Transporte, 
        on_delete=models.PROTECT, 
        related_name='validadores', 
        null=True, 
        blank=True
    ) 
    data_instalacao = models.DateField()
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"Validador {self.codigo} ({self.tipo})"


class Validacao(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.PROTECT, related_name='validacoes')
    validador = models.ForeignKey(Validador, on_delete=models.PROTECT, related_name='validacoes')
    transporte = models.ForeignKey(Transporte, on_delete=models.PROTECT, related_name='validacoes')
    data_hora = models.DateTimeField(auto_now_add=True)
    dentro_janela_integracao = models.BooleanField(default=False)
    valor_debitado = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    def __str__(self):
        return f"Validação {self.id} - Ticket {self.ticket_id}"