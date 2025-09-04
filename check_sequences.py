#!/usr/bin/env python3
"""
Скрипт для проверки наличия полных последовательностей в GPU результатах
"""

import json
import os

def check_sequences():
    """Проверяет наличие последовательностей в результатах"""
    
    # Пути к файлам
    cpu_file = "intel_arc_data/intel_cpu_results.json"
    gpu_file = "intel_arc_data/intel_arc_gpu_results.json"
    
    print("🔍 ПРОВЕРКА ПОСЛЕДОВАТЕЛЬНОСТЕЙ")
    print("=" * 50)
    
    # Проверяем CPU файл
    if os.path.exists(cpu_file):
        print(f"📁 CPU файл: {cpu_file}")
        try:
            with open(cpu_file, 'r', encoding='utf-8') as f:
                cpu_data = json.load(f)
            
            if cpu_data:
                sample = cpu_data[0]
                print(f"   ✅ Загружен: {len(cpu_data)} результатов")
                print(f"   📋 Пример CPU записи:")
                print(f"      Число: {sample.get('start_number')}")
                print(f"      Шаги: {sample.get('steps')}")
                print(f"      Устройство: {sample.get('device')}")
                
                if 'sequence' in sample and sample['sequence']:
                    print(f"      ✅ Последовательность: {len(sample['sequence'])} элементов")
                    print(f"         Начало: {sample['sequence'][:5]}...")
                    print(f"         Конец: ...{sample['sequence'][-5:]}")
                else:
                    print(f"      ❌ Последовательность отсутствует!")
            else:
                print(f"   ❌ Файл пустой")
                
        except Exception as e:
            print(f"   ❌ Ошибка чтения: {e}")
    else:
        print(f"❌ CPU файл не найден: {cpu_file}")
    
    print()
    
    # Проверяем GPU файл
    if os.path.exists(gpu_file):
        print(f"📁 GPU файл: {gpu_file}")
        try:
            with open(gpu_file, 'r', encoding='utf-8') as f:
                gpu_data = json.load(f)
            
            if gpu_data:
                sample = gpu_data[0]
                print(f"   ✅ Загружен: {len(gpu_data)} результатов")
                print(f"   📋 Пример GPU записи:")
                print(f"      Число: {sample.get('start_number')}")
                print(f"      Шаги: {sample.get('steps')}")
                print(f"      Устройство: {sample.get('device')}")
                
                if 'sequence' in sample and sample['sequence']:
                    print(f"      ✅ Последовательность: {len(sample['sequence'])} элементов")
                    print(f"         Начало: {sample['sequence'][:5]}...")
                    print(f"         Конец: ...{sample['sequence'][-5:]}")
                else:
                    print(f"      ❌ Последовательность отсутствует!")
            else:
                print(f"   ❌ Файл пустой")
                
        except Exception as e:
            print(f"   ❌ Ошибка чтения: {e}")
    else:
        print(f"❌ GPU файл не найден: {gpu_file}")
    
    print()
    
    # Сравниваем результаты
    if os.path.exists(cpu_file) and os.path.exists(gpu_file):
        try:
            with open(cpu_file, 'r', encoding='utf-8') as f:
                cpu_data = json.load(f)
            with open(gpu_file, 'r', encoding='utf-8') as f:
                gpu_data = json.load(f)
            
            print("🔍 СРАВНЕНИЕ CPU vs GPU:")
            print("=" * 30)
            
            # Найдем общие числа для сравнения
            cpu_numbers = {item['start_number']: item for item in cpu_data[:10]}
            gpu_numbers = {item['start_number']: item for item in gpu_data[:10]}
            
            common_numbers = set(cpu_numbers.keys()) & set(gpu_numbers.keys())
            
            if common_numbers:
                test_number = list(common_numbers)[0]
                cpu_result = cpu_numbers[test_number]
                gpu_result = gpu_numbers[test_number]
                
                print(f"🧪 Тестируем число: {test_number}")
                print(f"   CPU шаги: {cpu_result.get('steps')}")
                print(f"   GPU шаги: {gpu_result.get('steps')}")
                
                cpu_seq = cpu_result.get('sequence', [])
                gpu_seq = gpu_result.get('sequence', [])
                
                if cpu_seq and gpu_seq:
                    print(f"   CPU последовательность: {len(cpu_seq)} элементов")
                    print(f"   GPU последовательность: {len(gpu_seq)} элементов")
                    
                    if cpu_seq == gpu_seq:
                        print(f"   ✅ Последовательности идентичны!")
                    else:
                        print(f"   ⚠️ Последовательности различаются")
                        print(f"      CPU: {cpu_seq[:10]}...")
                        print(f"      GPU: {gpu_seq[:10]}...")
                else:
                    print(f"   ❌ Отсутствуют последовательности для сравнения")
            else:
                print("❌ Нет общих чисел для сравнения")
                
        except Exception as e:
            print(f"❌ Ошибка сравнения: {e}")

if __name__ == "__main__":
    check_sequences()
