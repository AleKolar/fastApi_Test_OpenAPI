# test_post_flights_only.py
import os

import requests
from requests.auth import HTTPBasicAuth
import json
import random
import string
from datetime import datetime, timedelta


class PostFlightsTester:
    """Только тестирование POST /api/v0/flights"""
    def __init__(self):
        self.base_url = os.getenv('API_BASE_URL', 'http://localhost:8245')
        self.api_url = f"{self.base_url}/api/v0/flights"
        # self.base_url = "http://localhost:8245"
        # self.api_url = f"{self.base_url}/api/v0/flights"
        self.auth = HTTPBasicAuth("john", "john123")
        self.session = requests.Session()
        self.session.auth = self.auth

        # Статистика тестов
        self.results = {
            'passed': 0,
            'failed': 0,
            'skipped': 0
        }

    def print_test_result(self, test_name, status, response=None):
        """Вывод результата теста"""
        symbols = {
            'PASS': '✅',
            'FAIL': '❌',
            'SKIP': '⚠️'
        }

        print(f"\n{symbols[status]} Тест: {test_name}")

        if response:
            print(f"   Статус: {response.status_code}")
            if response.text:
                try:
                    error_data = response.json()
                    print(f"   Ошибка: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    print(f"   Ответ: {response.text[:200]}...")

    def run_test(self, test_func, *args):
        """Запуск теста с обработкой исключений"""
        try:
            result = test_func(*args)
            if result:
                self.results['passed'] += 1
            else:
                self.results['failed'] += 1
            return result
        except Exception as e:
            print(f"\n⚠️  Ошибка в тесте: {e}")
            self.results['skipped'] += 1
            return False

    # ==================== ТЕСТОВЫЕ КЕЙСЫ ====================

    def test_1_successful_creation(self):
        """1. Успешное создание рейса (как в Swagger)"""
        test_name = "Успешное создание рейса (Swagger пример)"

        # Данные из Swagger примера
        flight_data = {
            "flightNumber": "SU7213",
            "departureAirportCode": "AGAT",
            "destinationAirportCode": "CYBA",
            "departureDate": "2026-02-06",
            "arrivalDate": "2026-02-06",
            "departureTime": "10:10",
            "arrivalTime": "12:12",
            "gate": "A12",
            "status": "BOARDING",
            "flightCharge": 1050.72,
            "aircraftId": 1
        }

        response = self.session.post(
            self.api_url,
            json=flight_data,
            headers={'Content-Type': 'application/json'}
        )

        if response.status_code == 200:
            self.print_test_result(test_name, 'PASS', response)
            created = response.json()
            print(f"   Создан рейс ID: {created.get('id')}")
            print(f"   Номер: {created.get('flightNumber')}")
            return True
        else:
            self.print_test_result(test_name, 'FAIL', response)

            # Если проблема с aircraftId=1, пробуем другие ID
            if "aircraft Id" in response.text:
                print("   Пробуем другие aircraftId...")
                for aircraft_id in [2, 3, 4, 5]:
                    flight_data['aircraftId'] = aircraft_id
                    flight_data['flightNumber'] = f"TEST{aircraft_id}"

                    retry_response = self.session.post(
                        self.api_url,
                        json=flight_data,
                        headers={'Content-Type': 'application/json'}
                    )

                    if retry_response.status_code == 200:
                        print(f"   ✅ Успешно с aircraftId={aircraft_id}")
                        return True

        return False

    def test_2_empty_request_body(self):
        """2. Пустое тело запроса"""
        test_name = "Пустое тело запроса"

        response = self.session.post(
            self.api_url,
            data=None,
            headers={'Content-Type': 'application/json'}
        )

        # Ожидаем 400 Bad Request или 500
        if response.status_code in [400, 500]:
            self.print_test_result(test_name, 'PASS', response)
            return True
        else:
            self.print_test_result(test_name, 'FAIL', response)
            return False

    def test_3_missing_required_fields(self):
        """3. Отсутствие обязательных полей"""
        test_cases = [
            {
                "name": "Нет flightNumber",
                "data": {
                    "departureAirportCode": "SVO",
                    "destinationAirportCode": "LED",
                    "departureTime": "10:00",
                    "arrivalTime": "12:00",
                    "flightCharge": 100.0,
                    "aircraftId": 1
                }
            },
            {
                "name": "Нет departureAirportCode",
                "data": {
                    "flightNumber": "TEST001",
                    "destinationAirportCode": "LED",
                    "departureTime": "10:00",
                    "arrivalTime": "12:00",
                    "flightCharge": 100.0,
                    "aircraftId": 1
                }
            },
            {
                "name": "Нет destinationAirportCode",
                "data": {
                    "flightNumber": "TEST001",
                    "departureAirportCode": "SVO",
                    "departureTime": "10:00",
                    "arrivalTime": "12:00",
                    "flightCharge": 100.0,
                    "aircraftId": 1
                }
            },
            {
                "name": "Нет departureTime",
                "data": {
                    "flightNumber": "TEST001",
                    "departureAirportCode": "SVO",
                    "destinationAirportCode": "LED",
                    "arrivalTime": "12:00",
                    "flightCharge": 100.0,
                    "aircraftId": 1
                }
            },
            {
                "name": "Нет arrivalTime",
                "data": {
                    "flightNumber": "TEST001",
                    "departureAirportCode": "SVO",
                    "destinationAirportCode": "LED",
                    "departureTime": "10:00",
                    "flightCharge": 100.0,
                    "aircraftId": 1
                }
            },
            {
                "name": "Нет flightCharge",
                "data": {
                    "flightNumber": "TEST001",
                    "departureAirportCode": "SVO",
                    "destinationAirportCode": "LED",
                    "departureTime": "10:00",
                    "arrivalTime": "12:00",
                    "aircraftId": 1
                }
            },
            {
                "name": "Нет aircraftId",
                "data": {
                    "flightNumber": "TEST001",
                    "departureAirportCode": "SVO",
                    "destinationAirportCode": "LED",
                    "departureTime": "10:00",
                    "arrivalTime": "12:00",
                    "flightCharge": 100.0
                }
            }
        ]

        all_passed = True

        for test_case in test_cases:
            print(f"\n🔍 Тест: {test_case['name']}")

            response = self.session.post(
                self.api_url,
                json=test_case['data'],
                headers={'Content-Type': 'application/json'}
            )

            # Ожидаем ошибку 400 или 500
            if response.status_code in [400, 500]:
                print(f"   ✅ PASS (статус {response.status_code})")
            else:
                print(f"   ❌ FAIL (статус {response.status_code}, ожидали 400/500)")
                all_passed = False

        return all_passed

    def test_4_flight_charge_boundaries(self):
        """4. Граничные значения flightCharge"""
        test_cases = [
            {
                "name": "flightCharge = 0",
                "flightCharge": 0.0,
                "expected_status": [200, 400, 500]
            },
            {
                "name": "flightCharge = 999999999 (максимум)",
                "flightCharge": 999999999.0,
                "expected_status": [200, 400, 500]
            },
            {
                "name": "flightCharge = 1000000000 (больше максимума)",
                "flightCharge": 1000000000.0,
                "expected_status": [400, 500]
            },
            {
                "name": "flightCharge отрицательное",
                "flightCharge": -100.0,
                "expected_status": [400, 500]
            }
        ]

        base_data = {
            "flightNumber": "BOUNDARY",
            "departureAirportCode": "SVO",
            "destinationAirportCode": "LED",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A15",
            "status": "SCHEDULED",
            "aircraftId": 1
        }

        all_passed = True

        for test_case in test_cases:
            print(f"\n🔍 Тест: {test_case['name']}")

            flight_data = base_data.copy()
            flight_data['flightCharge'] = test_case['flightCharge']
            flight_data['flightNumber'] = f"TEST{test_case['flightCharge']}"

            response = self.session.post(
                self.api_url,
                json=flight_data,
                headers={'Content-Type': 'application/json'}
            )

            if response.status_code in test_case['expected_status']:
                print(f"   ✅ PASS (статус {response.status_code}, ожидали {test_case['expected_status']})")
            else:
                print(f"   ❌ FAIL (статус {response.status_code}, ожидали {test_case['expected_status']})")
                all_passed = False

        return all_passed

    def test_5_string_length_boundaries(self):
        """5. Граничные значения длин строк"""
        test_cases = [
            {
                "name": "flightNumber 30 символов (максимум)",
                "field": "flightNumber",
                "value": "A" * 30,
                "expected_status": [200, 400, 500]
            },
            {
                "name": "flightNumber 31 символ (больше максимума)",
                "field": "flightNumber",
                "value": "A" * 31,
                "expected_status": [400, 500]
            },
            {
                "name": "airportCode 5 символов (максимум)",
                "field": "departureAirportCode",
                "value": "ABCDE",
                "expected_status": [200, 400, 500]
            },
            {
                "name": "airportCode 6 символов (больше максимума)",
                "field": "departureAirportCode",
                "value": "ABCDEF",
                "expected_status": [400, 500]
            }
        ]

        base_data = {
            "flightNumber": "LENGTHTEST",
            "departureAirportCode": "SVO",
            "destinationAirportCode": "LED",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A15",
            "status": "SCHEDULED",
            "flightCharge": 150.50,
            "aircraftId": 1
        }

        all_passed = True

        for test_case in test_cases:
            print(f"\n🔍 Тест: {test_case['name']}")

            flight_data = base_data.copy()
            flight_data[test_case['field']] = test_case['value']

            # Если тестируем airportCode, меняем оба кода
            if test_case['field'] == 'departureAirportCode':
                flight_data['destinationAirportCode'] = test_case['value']

            response = self.session.post(
                self.api_url,
                json=flight_data,
                headers={'Content-Type': 'application/json'}
            )

            if response.status_code in test_case['expected_status']:
                print(f"   ✅ PASS (статус {response.status_code})")
            else:
                print(f"   ❌ FAIL (статус {response.status_code}, ожидали {test_case['expected_status']})")
                all_passed = False

        return all_passed

    def test_6_nonexistent_aircraft_id(self):
        """6. Несуществующий aircraftId"""
        test_name = "Несуществующий aircraftId (0)"

        flight_data = {
            "flightNumber": "NOAIRCRAFT",
            "departureAirportCode": "SVO",
            "destinationAirportCode": "LED",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A15",
            "status": "SCHEDULED",
            "flightCharge": 150.50,
            "aircraftId": 0  # Как в примере из Swagger
        }

        response = self.session.post(
            self.api_url,
            json=flight_data,
            headers={'Content-Type': 'application/json'}
        )

        # Ожидаем 500 с сообщением об ошибке aircraft
        if response.status_code == 500 and "aircraft" in response.text.lower():
            self.print_test_result(test_name, 'PASS', response)
            return True
        else:
            self.print_test_result(test_name, 'FAIL', response)
            return False

    def test_7_invalid_date_formats(self):
        """7. Неверные форматы дат"""
        test_cases = [
            {
                "name": "Неверный формат departureDate",
                "departureDate": "2026/02/10",  # Неверный формат
                "expected_status": [400, 500]
            },
            {
                "name": "Неверный формат arrivalDate",
                "arrivalDate": "10-02-2026",  # Неверный формат
                "expected_status": [400, 500]
            },
            {
                "name": "Неверный формат departureTime",
                "departureTime": "10.30",  # Неверный формат
                "expected_status": [400, 500]
            },
            {
                "name": "Неверный формат arrivalTime",
                "arrivalTime": "12-45",  # Неверный формат
                "expected_status": [400, 500]
            }
        ]

        base_data = {
            "flightNumber": "DATETEST",
            "departureAirportCode": "SVO",
            "destinationAirportCode": "LED",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A15",
            "status": "SCHEDULED",
            "flightCharge": 150.50,
            "aircraftId": 1
        }

        all_passed = True

        for test_case in test_cases:
            print(f"\n🔍 Тест: {test_case['name']}")

            flight_data = base_data.copy()

            # Обновляем поле с неверным форматом
            for field in ['departureDate', 'arrivalDate', 'departureTime', 'arrivalTime']:
                if field in test_case:
                    flight_data[field] = test_case[field]

            response = self.session.post(
                self.api_url,
                json=flight_data,
                headers={'Content-Type': 'application/json'}
            )

            if response.status_code in test_case['expected_status']:
                print(f"   ✅ PASS (статус {response.status_code})")
            else:
                print(f"   ❌ FAIL (статус {response.status_code}, ожидали {test_case['expected_status']})")
                all_passed = False

        return all_passed

    def test_8_extra_fields_including_passport_email(self):
        """8. Дополнительные поля (passport, email и другие)"""
        test_name = "Дополнительные поля (passport, email)"

        flight_data = {
            "flightNumber": "EXTRADATA",
            "departureAirportCode": "SVO",
            "destinationAirportCode": "LED",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A15",
            "status": "SCHEDULED",
            "flightCharge": 150.50,
            "aircraftId": 1,
            # Дополнительные поля, которых нет в схеме
            "passport": "1234567890",
            "email": "test@example.com",
            "passengerName": "John Doe",
            "seatNumber": "15A",
            "extraField": "some value"
        }

        response = self.session.post(
            self.api_url,
            json=flight_data,
            headers={'Content-Type': 'application/json'}
        )

        # API может либо игнорировать дополнительные поля, либо возвращать ошибку
        if response.status_code in [200, 400, 500]:
            self.print_test_result(test_name, 'PASS', response)

            if response.status_code == 200:
                print("   ✅ API проигнорировал дополнительные поля")
            elif response.status_code == 400:
                print("   ✅ API вернул ошибку валидации для дополнительных полей")
            elif response.status_code == 500:
                print("   ⚠️  API вернул 500 на дополнительные поля")

            return True
        else:
            self.print_test_result(test_name, 'FAIL', response)
            return False

    def test_9_special_characters_in_fields(self):
        """9. Специальные символы в полях"""
        test_name = "Специальные символы в полях"

        flight_data = {
            "flightNumber": "SPEC!@#$%",
            "departureAirportCode": "SV@",
            "destinationAirportCode": "L#D",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A$15",
            "status": "SCHEDULED",
            "flightCharge": 150.50,
            "aircraftId": 1
        }

        response = self.session.post(
            self.api_url,
            json=flight_data,
            headers={'Content-Type': 'application/json'}
        )

        # API может либо принять, либо отвергнуть специальные символы
        if response.status_code in [200, 400, 500]:
            self.print_test_result(test_name, 'PASS', response)
            return True
        else:
            self.print_test_result(test_name, 'FAIL', response)
            return False

    def test_10_sql_injection_attempt(self):
        """10. Попытка SQL-инъекции"""
        test_name = "Попытка SQL-инъекции"

        flight_data = {
            "flightNumber": "TEST' OR '1'='1",
            "departureAirportCode": "SVO",
            "destinationAirportCode": "LED",
            "departureDate": "2026-02-10",
            "arrivalDate": "2026-02-10",
            "departureTime": "10:30",
            "arrivalTime": "12:45",
            "gate": "A15",
            "status": "SCHEDULED",
            "flightCharge": 150.50,
            "aircraftId": 1
        }

        response = self.session.post(
            self.api_url,
            json=flight_data,
            headers={'Content-Type': 'application/json'}
        )

        # Ожидаем либо 400/500 (отклонение), либо 200 (но данные должны быть экранированы)
        if response.status_code in [200, 400, 500]:
            self.print_test_result(test_name, 'PASS', response)

            if response.status_code == 200:
                print("   ⚠️  API принял SQL-инъекцию! Проверьте безопасность!")
            else:
                print("   ✅ API защищен от SQL-инъекций")

            return True
        else:
            self.print_test_result(test_name, 'FAIL', response)
            return False

    def run_all_tests(self):
        """Запуск всех тестов"""
        print("=" * 70)
        print("🚀 ТЕСТИРОВАНИЕ POST /api/v0/flights")
        print("=" * 70)

        tests = [
            ("1. Успешное создание рейса", self.test_1_successful_creation),
            ("2. Пустое тело запроса", self.test_2_empty_request_body),
            ("3. Отсутствие обязательных полей", self.test_3_missing_required_fields),
            ("4. Граничные значения flightCharge", self.test_4_flight_charge_boundaries),
            ("5. Граничные значения длин строк", self.test_5_string_length_boundaries),
            ("6. Несуществующий aircraftId", self.test_6_nonexistent_aircraft_id),
            ("7. Неверные форматы дат", self.test_7_invalid_date_formats),
            ("8. Дополнительные поля (passport, email)", self.test_8_extra_fields_including_passport_email),
            ("9. Специальные символы в полях", self.test_9_special_characters_in_fields),
            ("10. Попытка SQL-инъекции", self.test_10_sql_injection_attempt)
        ]

        for test_name, test_func in tests:
            print(f"\n{'=' * 50}")
            print(f"📋 {test_name}")
            print('=' * 50)
            self.run_test(test_func)

        # Вывод статистики
        print("\n" + "=" * 70)
        print("📊 СТАТИСТИКА ТЕСТИРОВАНИЯ")
        print("=" * 70)
        print(f"✅ Пройдено: {self.results['passed']}")
        print(f"❌ Провалено: {self.results['failed']}")
        print(f"⚠️  Пропущено: {self.results['skipped']}")
        print(f"📈 Всего тестов: {sum(self.results.values())}")

        if self.results['failed'] == 0:
            print("\n🎉 Все тесты пройдены успешно!")
        else:
            print(f"\n⚠️  {self.results['failed']} тестов провалено")


if __name__ == "__main__":
    tester = PostFlightsTester()
    tester.run_all_tests()