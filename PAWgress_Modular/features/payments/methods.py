"""Payment abstraction, encapsulation and polymorphic validation."""
from abc import ABC, abstractmethod
from features.validation import ensure, required

class PaymentMethod(ABC):

    def __init__(self, fields):
        self.__fields = tuple(fields)
    fields = property(lambda self: self.__fields)

    @abstractmethod
    def validate(self, values):
        details = {key: required(values.get(title, '').strip()) for key, title in self.__fields}
        ensure(all((len(v) <= 100 for v in details.values())), 'Maximum 100 characters per field.')
        return details


class CashPayment(PaymentMethod):

    def validate(self, values):
        return super().validate(values)


class GCashPayment(PaymentMethod):

    def validate(self, values):
        details = super().validate(values)
        ensure(len(details['last4']) == 4 and details['last4'].isascii() and details['last4'].isdigit(), 'Enter exactly four numeric digits.')
        return details


METHODS = {'Cash': CashPayment([('payer_name', 'Payer name')]), 'GCash': GCashPayment([('payer_name', 'GCash sender name'), ('last4', 'Mobile number (last 4 digits)'), ('reference', 'GCash transaction reference')])}
