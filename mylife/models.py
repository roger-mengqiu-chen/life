from datetime import datetime, timedelta

from dateutil.relativedelta import relativedelta
from django.db import models
from django.utils import timezone
from django.utils.html import format_html


class Gender(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Location(models.Model):
    name = models.CharField(max_length=255, null=True, blank=True)
    unit_no = models.IntegerField(null=True, blank=True)
    building_no = models.IntegerField(null=True, blank=True)
    street_no = models.CharField(max_length=255, null=True, blank=True)
    street_name = models.CharField(max_length=255, null=True, blank=True)
    city = models.CharField(max_length=255, null=True, blank=True)
    state = models.CharField(max_length=255, null=True, blank=True)
    zip_code = models.CharField(max_length=255, null=True, blank=True)
    country = models.CharField(max_length=255, null=True, blank=True)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Location"
        unique_together = ('lat', 'lng',)

    def __str__(self):
        return (f'{self.name or ""} {self.lat or ""}, {self.lng or ""} '
                f'{self.city or ""} {self.country}')


class Merchant(models.Model):
    name = models.CharField(max_length=255)
    location = models.ForeignKey(Location,
                                 on_delete=models.CASCADE,
                                 null=True,
                                 blank=True)
    website = models.URLField(null=True, blank=True)
    phone = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'location'],
                                    name='unique_merchant_name'),
        ]
        ordering = ['name']

    def __str__(self):
        return self.name


class Currency(models.Model):
    code = models.CharField(max_length=10, unique=True)

    class Meta:
        verbose_name_plural = "Currencies"
        ordering = ['code']

    def __str__(self):
        return self.code


class CurrencyHistory(models.Model):
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)
    date = models.DateField()
    exchange_rate = models.FloatField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['currency', 'date'],
                                    name='unique_currency_date'),
        ]
        verbose_name_plural = "Currency Histories"


class Person(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100,
                                 null=True,
                                 blank=True)
    merchant = models.ForeignKey(Merchant,
                                 on_delete=models.PROTECT,
                                 null=True,
                                 blank=True)
    gender = models.ForeignKey(Gender,
                               on_delete=models.PROTECT)

    class Meta:
        verbose_name_plural = "People"

    def __str__(self):
        return self.first_name + " " + (self.last_name or '')


class TransactionType(models.Model):
    name = models.CharField(max_length=255)
    is_income = models.BooleanField(default=False)
    is_transfer = models.BooleanField(default=False)
    is_expense = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class TransactionCategory(models.Model):
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=255, null=True, blank=True)
    budget = models.DecimalField(max_digits=10,
                                 decimal_places=2,
                                 null=True,
                                 blank=True)

    class Meta:
        verbose_name_plural = "Transaction Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

    def show_color(self):
        if self.color:
            return format_html(
                '<span style="color:{}">&#x25A0;</span>',
                self.color
            )
        else:
            return ''


class Transaction(models.Model):
    amount = models.FloatField()
    transaction_time = models.DateField()
    transaction_type = models.ForeignKey(TransactionType,
                                         on_delete=models.PROTECT)
    merchant = models.ForeignKey(Merchant,
                                 on_delete=models.PROTECT)
    category = models.ForeignKey(TransactionCategory,
                                 on_delete=models.PROTECT)

    def __str__(self):
        return (f"{self.transaction_time} "
                f"- {self.merchant.name} "
                f"- {self.transaction_type.name} "
                f"- {self.amount}")


class Report(models.Model):
    date = models.DateField()
    total_expense = models.FloatField(default=0, blank=True)
    total_income = models.FloatField(default=0, blank=True)


class ReportLine(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE)
    category = models.ForeignKey(TransactionCategory, on_delete=models.PROTECT)
    amount = models.FloatField(default=0, blank=True)
    percentage = models.FloatField(default=0, blank=True)


class AccountType(models.Model):
    name = models.CharField(max_length=255, unique=True)
    is_asset = models.BooleanField(default=False)
    is_liability = models.BooleanField(default=False)
    is_cash = models.BooleanField(default=False)
    is_investment = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Bank(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Account(models.Model):
    name = models.CharField(max_length=255)
    bank = models.ForeignKey(Bank, on_delete=models.PROTECT, null=True, blank=True)
    account_no = models.IntegerField(null=True, blank=True)
    type = models.ForeignKey(AccountType, on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class InvestmentType(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Investment(models.Model):
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    start_date = models.DateField(null=True, blank=False)
    due_date = models.DateField(null=True, blank=True)
    sold_date = models.DateField(null=True, blank=True)
    hold_days = models.IntegerField(default=0)
    holding = models.BooleanField(default=True)
    amount = models.FloatField(default=0, blank=True)
    interest_rate = models.FloatField(default=0, blank=True)
    profit_rate = models.FloatField(default=0, blank=True)
    note = models.TextField(null=True, blank=True)
    holder = models.ForeignKey(Person, on_delete=models.PROTECT, null=True, blank=True)
    currency = models.ForeignKey(
        Currency, on_delete=models.PROTECT, null=True, blank=True
    )
    investment_type = models.ForeignKey(
        InvestmentType, on_delete=models.PROTECT, null=True, blank=True
    )

    def __str__(self):
        return f'{self.due_date} - {self.amount}'


class History(models.Model):
    date = models.DateField(auto_now=True, unique=True)
    sum = models.FloatField(default=0, blank=True)
    wire_transfer_sum = models.FloatField(default=0, blank=True)
    investment_sum = models.FloatField(default=0, blank=True)
    existing_sum = models.FloatField(default=0,
                                     blank=True,
                                     help_text="Existing sum is total - car/house")

    class Meta:
        verbose_name_plural = "Histories"

    def __str__(self):
        return datetime.strftime(self.date, "%Y-%m-%d")

    def calculate_sum(self):
        account_histories = self.accounthistory_set.all()
        total = 0
        investment_total = 0
        car_house = 0
        for account_history in account_histories:
            total += account_history.account_amount
            if account_history.account.type.name.lower() == 'investment':
                investment_total += account_history.account_amount

            if (account_history.account.name.lower() == 'car'
                    or account_history.account.name.lower() == 'house'):
                car_house += account_history.account_amount
        self.sum = round(total, 2)
        self.investment_sum = round(investment_total, 2)
        self.existing_sum = round(total - car_house, 2)
        return total

    def calculate_wire_transfer(self):
        wire_transfer = Transaction.objects.filter(
            transaction_type__name__iexact='wire transfer')
        total = 0
        for wire_transfer in wire_transfer:
            total += wire_transfer.amount
        self.wire_transfer_sum = round(total, 2)
        return total


class AccountHistory(models.Model):
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    history = models.ForeignKey(History, on_delete=models.CASCADE)
    account_amount = models.FloatField(default=0, blank=True)

    class Meta:
        unique_together = ('account', 'history')

    def __str__(self):
        return self.account.name


class EventType(models.Model):
    name = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name'], name='unique_event_name'),
        ]

    def __str__(self):
        return self.name


class Event(models.Model):
    event_type = models.ForeignKey(EventType,
                                   on_delete=models.PROTECT)
    event_time = models.DateTimeField()
    location = models.ForeignKey(Location,
                                 on_delete=models.PROTECT)
    name = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True, null=True)
    people = models.ManyToManyField(Person)

    def __str__(self):
        return self.name

    def passed_time(self):
        now = timezone.now()
        event_time = self.event_time
        if timezone.is_aware(now) and timezone.is_aware(event_time):
            now = timezone.localtime(now)
            event_time = timezone.localtime(event_time)
        delta = relativedelta(now.date(), event_time.date())
        result = ""
        if delta.years > 0:
            result += f"{delta.years} years "
        if delta.months > 0:
            result += f"{delta.months} months "
        result += f"{delta.days} days "
        return result.strip()


class UtilityType(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name.title()


class UtilityTransaction(models.Model):
    amount = models.FloatField()
    usage = models.FloatField()
    start_time = models.DateField()
    end_time = models.DateField()
    year = models.IntegerField(blank=True, null=True)
    month = models.IntegerField(blank=True, null=True)
    days = models.IntegerField(blank=True, null=True)
    usage_per_day = models.FloatField(blank=True, null=True)
    cost_per_day = models.FloatField(blank=True, null=True)
    cost_per_unit = models.FloatField(blank=True, null=True)
    type = models.ForeignKey(UtilityType, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        days = (self.end_time - self.start_time).days
        mid = self.start_time + timedelta(days=15)
        self.days = days
        self.year = mid.year
        self.month = mid.month
        self.usage_per_day = self.usage / days
        self.cost_per_day = self.amount / days
        self.cost_per_unit = self.amount / self.usage if self.usage > 0 else 0
        super().save(*args, **kwargs)
