#!/usr/bin/env python3
"""
Тест для проверки корректности GPU последовательностей
"""

import sys
import os

# Добавляем путь к модулям
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from intel_arc_parallel import IntelArcGPUComputer

def test_sequence_correctness():
    """Тестирует корректность GPU последовательностей"""
    
    print("🧪 ТЕСТ КОРРЕКТНОСТИ GPU ПОСЛЕДОВАТЕЛЬНОСТЕЙ")
    print("=" * 50)
    
    # Инициализируем GPU
    try:
        gpu = IntelArcGPUComputer()
        if not gpu.gpu_available:
            print("❌ GPU недоступен для тестирования")
            return
        
        print(f"✅ GPU инициализирован: {gpu.gpu_type}")
        print()
        
        # Тестовые числа
        test_numbers = [27, 13, 7, 9, 19]
        
        print("🔢 Тестируем числа:", test_numbers)
        print()
        
        # Вычисляем на GPU
        gpu_results = gpu.compute_collatz_intel_opencl(test_numbers)
        
        # Проверяем каждое число
        for i, test_num in enumerate(test_numbers):
            if i < len(gpu_results):
                result = gpu_results[i]
                
                print(f"📊 Число {test_num}:")
                print(f"   Шаги: {result.steps}")
                print(f"   Макс значение: {result.max_value}")
                print(f"   Устройство: {result.device}")
                
                if result.sequence:
                    print(f"   ✅ Последовательность: {len(result.sequence)} элементов")
                    print(f"      Начало: {result.sequence[:8]}")
                    print(f"      Конец: {result.sequence[-5:]}")
                    
                    # Проверяем правильность
                    if result.sequence[0] == test_num and result.sequence[-1] == 1:
                        print(f"   ✅ Последовательность корректна")
                    else:
                        print(f"   ❌ Последовательность некорректна!")
                        print(f"      Ожидается начало: {test_num}, получено: {result.sequence[0]}")
                        print(f"      Ожидается конец: 1, получено: {result.sequence[-1]}")
                    
                    # Проверяем несколько шагов вручную
                    manual_check = manual_collatz_sequence(test_num)
                    if result.sequence == manual_check:
                        print(f"   ✅ Совпадает с ручным расчетом")
                    else:
                        print(f"   ❌ Не совпадает с ручным расчетом!")
                        print(f"      GPU: {result.sequence[:10]}")
                        print(f"      Ручной: {manual_check[:10]}")
                else:
                    print(f"   ❌ Последовательность отсутствует")
                
                print()
            else:
                print(f"❌ Результат для {test_num} не найден")
                
    except Exception as e:
        print(f"❌ Ошибка тестирования: {e}")
        import traceback
        traceback.print_exc()

def manual_collatz_sequence(n):
    """Ручное вычисление последовательности Коллатца"""
    sequence = [n]
    current = n
    steps = 0
    
    while current != 1 and steps < 1000:
        if current & 1:
            current = current * 3 + 1
        else:
            current >>= 1
        sequence.append(current)
        steps += 1
    
    return sequence

if __name__ == "__main__":
    test_sequence_correctness()
