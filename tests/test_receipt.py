import pytest
import allure
from receipt_generator import ReceiptGenerator

@allure.feature("Модуль чеков")
class TestReceipt:

    @allure.story("Подсчет итогов")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("items, discount, expected_total", [
        ([{"name": "Бассейн", "quantity": 2, "price": 500}], 10, 1080.0),
        ([{"name": "Тренажер", "quantity": 1, "price": 1000}], 0, 1200.0),
    ])
    def test_calculation_logic(self, items, discount, expected_total):
        with allure.step("Создаем объект и считаем суммы"):
            rg = ReceiptGenerator(items, discount_pct=discount)
            result = rg.calculate_totals()

        with allure.step(f"Сверяем итог с ожидаемым значением {expected_total}"):
            assert result["total"] == expected_total

    @allure.story("Проверка данных")
    @pytest.mark.parametrize("items, discount, error_msg", [
        ([], 0, "Список услуг пуст"),
        ([{"name": "Х", "quantity": 1, "price": -100}], 0, "Ошибка в цене"),
        ([{"name": "Х", "quantity": 1, "price": 100}], 51, "Скидка превышает допустимый максимум"),
    ])
    def test_validation_errors(self, items, discount, error_msg):
        with allure.step("Ожидаем ValueError при неверных входных данных"):
            with pytest.raises(ValueError) as excinfo:
                ReceiptGenerator(items, discount_pct=discount)
            assert error_msg in str(excinfo.value)

    @allure.story("Формирование текста чека")
    def test_payment_methods(self):
        items = [{"name": "Групповое занятие", "quantity": 1, "price": 800}]

        with allure.step("Передаем кастомный способ оплаты"):
            rg = ReceiptGenerator(items, payment_method="Безналичный расчет")
            receipt = rg.generate_text_receipt()
            assert "Оплата: Безналичный расчет" in receipt
            allure.attach(receipt, name="Сформированный чек", attachment_type=allure.attachment_type.TEXT)

    @allure.story("Краевые сценарии")
    def test_edge_cases(self):
        with allure.step("Обрезка длинного названия позиции"):
            items = [{"name": "Очень длинное название услуги которое должно обрезаться", "quantity": 1, "price": 100}]
            rg = ReceiptGenerator(items)
            receipt = rg.generate_text_receipt()
            assert "Очень длинное назван" in receipt

        with allure.step("Нулевой налог"):
            rg = ReceiptGenerator([{"name": "Услуга", "quantity": 1, "price": 100}], tax_pct=0)
            assert rg.calculate_totals()["tax"] == 0
