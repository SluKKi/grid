from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ReceiptLine:
    title: str
    qty: int
    unit_price: float

    @property
    def line_total(self):
        return self.qty * self.unit_price


class ReceiptGenerator:
    def __init__(self, items, discount_pct=0, tax_pct=20, payment_method="Карта"):
        self._validate(items=items, discount=discount_pct)
        self.items = [self._to_line(raw_item) for raw_item in items]
        self.discount_pct = discount_pct
        self.tax_pct = tax_pct
        self.payment_method = payment_method

    def _to_line(self, item):
        return ReceiptLine(
            title=item["name"],
            qty=item["quantity"],
            unit_price=item["price"],
        )

    def _validate(self, items, discount):
        if len(items) == 0:
            raise ValueError("Список услуг пуст")
        if discount > 50:
            raise ValueError("Скидка превышает допустимый максимум")
        for item in items:
            if item["price"] < 0 or item["quantity"] <= 0:
                raise ValueError("Ошибка в цене или количестве")

    def calculate_totals(self):
        subtotal = sum(line.line_total for line in self.items)
        discount_amount = round(subtotal * (self.discount_pct / 100), 2)
        total_before_tax = subtotal - discount_amount
        vat = round(total_before_tax * (self.tax_pct / 100), 2)
        payable = total_before_tax + vat

        return {
            "subtotal": subtotal,
            "discount": discount_amount,
            "total_no_tax": total_before_tax,
            "tax": vat,
            "total": payable,
        }

    def _render_position_line(self, line):
        short_name = line.title[:20]
        return f"{short_name:<20} {line.qty:<7} {line.unit_price:<7} {line.line_total}"

    def generate_text_receipt(self):
        totals = self.calculate_totals()
        issued_at = datetime.now().strftime("%d.%m.%Y %H:%M")
        receipt_lines = [
            "ФИТНЕС-ЦЕНТР \"ВЕКТОР\"",
            f"Время: {issued_at}    Документ №: 9027",
            "-" * 41,
            f"{'Позиция':<20} {'Кол-во':<7} {'Цена':<7} {'Сумма'}",
        ]

        receipt_lines.extend(self._render_position_line(line) for line in self.items)
        receipt_lines.extend(
            [
                "-" * 41,
                f"Сумма услуг: {totals['subtotal']:>28}",
                f"Скидка ({self.discount_pct}%): {f'-{totals['discount']}':>27}",
                f"Без НДС: {totals['total_no_tax']:>31}",
                f"НДС ({self.tax_pct}%): {totals['tax']:>29}",
                "=" * 41,
                f"К оплате: {totals['total']:>28.2f} ₽",
                f"Оплата: {self.payment_method}",
                "Желаем отличной тренировки!",
                "=" * 41,
            ]
        )
        return "\n".join(receipt_lines)
