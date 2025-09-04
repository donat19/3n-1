#!/usr/bin/env python3
"""
Интерактивный запуск Intel Arc системы с пользовательскими параметрами
"""
import asyncio
from intel_arc_parallel import IntelArcParallelSystem


def get_user_input():
    """Интерактивный ввод параметров от пользователя"""
    print("🎯 НАСТРОЙКА ПАРАЛЛЕЛЬНОЙ СИСТЕМЫ КОЛЛАТЦА")
    print("="*60)
    
    # Количество чисел
    while True:
        try:
            print("\n🔢 Сколько чисел обработать?")
            print("   Примеры: 1000, 10000, 100000, 1000000")
            print("   Рекомендации:")
            print("   • 1,000 - быстрый тест (< 1 сек)")
            print("   • 10,000 - демонстрация (< 5 сек)")
            print("   • 100,000 - средняя нагрузка (< 30 сек)")
            print("   • 1,000,000 - высокая нагрузка (несколько минут)")
            
            count_input = input("\n→ Количество чисел: ").strip()
            
            if not count_input:
                print("❌ Введите число!")
                continue
            
            # Обрабатываем различные форматы ввода
            count_input = count_input.replace(',', '').replace(' ', '').replace('k', '000').replace('K', '000')
            count_input = count_input.replace('m', '000000').replace('M', '000000')
            
            count = int(count_input)
            
            if count <= 0:
                print("❌ Количество должно быть больше 0!")
                continue
            elif count > 50_000_000:
                print("⚠️ Очень большое число! Это займет часы.")
                confirm = input(f"Точно обработать {count:,} чисел? (y/n): ")
                if confirm.lower() != 'y':
                    continue
            
            break
            
        except ValueError:
            print("❌ Введите корректное число! (можно использовать 10k, 1m)")
            continue
    
    # Максимальное значение
    while True:
        try:
            print(f"\n🎲 Максимальное значение чисел?")
            print(f"   По умолчанию: {count * 10:,}")
            print("   Чем больше значение, тем сложнее вычисления")
            
            max_input = input(f"\n→ Максимальное значение (Enter = {count * 10:,}): ").strip()
            
            if not max_input:
                max_value = max(count * 10, 100000)
                break
            
            max_input = max_input.replace(',', '').replace(' ', '').replace('k', '000').replace('K', '000')
            max_input = max_input.replace('m', '000000').replace('M', '000000')
            
            max_value = int(max_input)
            
            if max_value <= 0:
                print("❌ Максимальное значение должно быть больше 0!")
                continue
            elif max_value < count:
                print("⚠️ Максимальное значение меньше количества чисел!")
                print("Могут быть повторения при генерации случайных чисел.")
                confirm = input("Продолжить? (y/n): ")
                if confirm.lower() != 'y':
                    continue
            
            break
            
        except ValueError:
            print("❌ Введите корректное число!")
            continue
    
    # Дополнительные настройки
    print(f"\n⚙️ Дополнительные настройки:")
    
    # Соотношение CPU/GPU
    while True:
        try:
            print("\n🔄 Соотношение CPU/GPU обработки:")
            print("   1. Автоматическое (рекомендуется)")
            print("   2. Больше на GPU (70% GPU, 30% CPU)")
            print("   3. Больше на CPU (70% CPU, 30% GPU)")
            print("   4. Только GPU")
            print("   5. Только CPU")
            
            ratio_choice = input("\n→ Выбор (1-5): ").strip()
            
            if ratio_choice == '1':
                cpu_ratio = 0.2  # 20% CPU, 80% GPU (автоматическое)
                distribution = "Автоматическое"
            elif ratio_choice == '2':
                cpu_ratio = 0.3  # 30% CPU, 70% GPU
                distribution = "Больше GPU"
            elif ratio_choice == '3':
                cpu_ratio = 0.7  # 70% CPU, 30% GPU
                distribution = "Больше CPU"
            elif ratio_choice == '4':
                cpu_ratio = 0.0  # 0% CPU, 100% GPU
                distribution = "Только GPU"
            elif ratio_choice == '5':
                cpu_ratio = 1.0  # 100% CPU, 0% GPU
                distribution = "Только CPU"
            else:
                print("❌ Выберите от 1 до 5!")
                continue
            
            break
            
        except:
            continue
    
    # Итоговая информация
    print(f"\n📋 ИТОГОВЫЕ НАСТРОЙКИ:")
    print(f"   Количество чисел: {count:,}")
    print(f"   Максимальное значение: {max_value:,}")
    print(f"   Распределение нагрузки: {distribution}")
    
    # Оценка времени
    estimated_time = estimate_processing_time(count)
    if estimated_time > 0:
        if estimated_time < 60:
            print(f"   ⏱️ Примерное время: {estimated_time:.1f} сек")
        elif estimated_time < 3600:
            print(f"   ⏱️ Примерное время: {estimated_time/60:.1f} мин")
        else:
            print(f"   ⏱️ Примерное время: {estimated_time/3600:.1f} ч")
    
    # Размер результатов
    estimated_size = count * 0.4  # Примерно 400 байт на результат
    if estimated_size < 1024:
        print(f"   💾 Размер результатов: ~{estimated_size:.0f} байт")
    elif estimated_size < 1024*1024:
        print(f"   💾 Размер результатов: ~{estimated_size/1024:.1f} KB")
    else:
        print(f"   💾 Размер результатов: ~{estimated_size/(1024*1024):.1f} MB")
    
    # Финальное подтверждение
    print(f"\n🚀 Начать обработку?")
    confirm = input("→ (y/n): ")
    
    if confirm.lower() != 'y':
        print("❌ Обработка отменена")
        return None
    
    return {
        'count': count,
        'max_value': max_value,
        'cpu_ratio': cpu_ratio,
        'distribution': distribution
    }


def estimate_processing_time(count: int) -> float:
    """Оценивает время обработки на основе тестов"""
    # Базируемся на результатах: 43,231 чисел/сек для больших объемов
    if count < 1000:
        speed = 3000   # чисел/сек (много накладных расходов)
    elif count < 10000:
        speed = 15000  # чисел/сек
    elif count < 100000:
        speed = 35000  # чисел/сек
    else:
        speed = 43000  # чисел/сек (оптимальная скорость)
    
    return count / speed


async def run_custom_system(params):
    """Запускает систему с пользовательскими параметрами"""
    print(f"\n🔥 ЗАПУСК ОБРАБОТКИ")
    print("="*50)
    
    # Создаем систему
    system = IntelArcParallelSystem()
    
    # Настраиваем размеры батчей в зависимости от соотношения
    cpu_ratio = params['cpu_ratio']
    
    if cpu_ratio == 0.0:  # Только GPU
        system.cpu_batch_size = 0
        system.gpu_batch_size = 1000
    elif cpu_ratio == 1.0:  # Только CPU
        system.cpu_batch_size = 100
        system.gpu_batch_size = 0
    else:  # Смешанная обработка
        system.cpu_batch_size = int(50 * cpu_ratio * 2)  # Масштабируем
        system.gpu_batch_size = int(500 * (1 - cpu_ratio) * 2)
    
    print(f"🎯 Параметры системы:")
    print(f"   CPU батч: {system.cpu_batch_size}")
    print(f"   GPU батч: {system.gpu_batch_size}")
    print(f"   Распределение: {params['distribution']}")
    
    try:
        import time
        start_time = time.time()
        
        # Генерируем числа
        print(f"\n📊 Генерация {params['count']:,} случайных чисел...")
        numbers = system.generate_numbers(params['count'], params['max_value'])
        
        # Модифицируем распределение чисел
        cpu_count = int(params['count'] * cpu_ratio)
        gpu_count = params['count'] - cpu_count
        
        # Обрабатываем с пользовательским распределением
        await process_with_custom_distribution(system, numbers, cpu_count, gpu_count)
        
        # Сохраняем результаты
        await system.save_results()
        
        total_time = time.time() - start_time
        
        print(f"\n🎉 ОБРАБОТКА ЗАВЕРШЕНА!")
        print(f"⏱️ Общее время: {total_time:.2f} секунд")
        print(f"🚀 Скорость: {system.total_processed/total_time:.0f} чисел/сек")
        print(f"🖥️ CPU результатов: {len(system.cpu_results):,}")
        print(f"🎮 GPU результатов: {len(system.gpu_results):,}")
        
        # Дополнительная статистика
        if system.gpu_computer.gpu_available and system.cpu_results and system.gpu_results:
            stats = system._calculate_statistics()
            
            print(f"\n📈 ПРОИЗВОДИТЕЛЬНОСТЬ:")
            print(f"CPU среднее время: {stats.get('avg_time_cpu', 0):.6f} сек")
            print(f"GPU среднее время: {stats.get('avg_time_gpu', 0):.6f} сек")
            print(f"Intel Arc ускорение: {stats.get('gpu_speedup', 1):.2f}x")
        
        print(f"\n📁 Результаты сохранены в папке: {system.output_dir}")
        
    except KeyboardInterrupt:
        print(f"\n⏹️ Обработка прервана пользователем")
        if system.cpu_results or system.gpu_results:
            await system.save_results()
            print(f"💾 Частичные результаты сохранены")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


async def process_with_custom_distribution(system, numbers, cpu_count, gpu_count):
    """Обрабатывает числа с пользовательским распределением"""
    print(f"\n🚀 Запуск обработки:")
    print(f"📊 Распределение: CPU {cpu_count:,}, GPU {gpu_count:,}")
    
    # Разделяем числа
    cpu_numbers = numbers[:cpu_count] if cpu_count > 0 else []
    gpu_numbers = numbers[cpu_count:cpu_count + gpu_count] if gpu_count > 0 else []
    
    # Обрабатываем как обычно, но с пользовательским распределением
    import time
    from concurrent.futures import ProcessPoolExecutor
    from intel_arc_parallel import compute_collatz_cpu_parallel
    from dataclasses import asdict
    
    start_time = time.time()
    
    # CPU обработка
    if cpu_numbers:
        print(f"🖥️ Обработка {len(cpu_numbers):,} чисел на CPU...")
        cpu_batches = [cpu_numbers[i:i + max(system.cpu_batch_size, 1)] 
                      for i in range(0, len(cpu_numbers), max(system.cpu_batch_size, 1))]
        
        with ProcessPoolExecutor(max_workers=system.max_cpu_workers) as executor:
            cpu_futures = [executor.submit(compute_collatz_cpu_parallel, batch) 
                          for batch in cpu_batches]
            
            for future in cpu_futures:
                results = future.result()
                system.cpu_results.extend(results)
    
    # GPU обработка
    if gpu_numbers and system.gpu_computer.gpu_available:
        print(f"🎮 Обработка {len(gpu_numbers):,} чисел на Intel Arc GPU...")
        gpu_batches = [gpu_numbers[i:i + max(system.gpu_batch_size, 1)]
                      for i in range(0, len(gpu_numbers), max(system.gpu_batch_size, 1))]
        
        for batch in gpu_batches:
            gpu_results = system.gpu_computer.compute_batch(batch)
            gpu_results_dict = [asdict(result) for result in gpu_results]
            system.gpu_results.extend(gpu_results_dict)
    
    elif gpu_numbers:
        print(f"⚠️ GPU недоступен, GPU числа обрабатываются на CPU...")
        gpu_batches = [gpu_numbers[i:i + max(system.cpu_batch_size, 1)]
                      for i in range(0, len(gpu_numbers), max(system.cpu_batch_size, 1))]
        
        with ProcessPoolExecutor(max_workers=system.max_cpu_workers) as executor:
            gpu_cpu_futures = [executor.submit(compute_collatz_cpu_parallel, batch) 
                              for batch in gpu_batches]
            
            for future in gpu_cpu_futures:
                results = future.result()
                for result in results:
                    result['device'] = 'gpu_fallback_cpu'
                system.gpu_results.extend(results)
    
    system.total_processed = len(system.cpu_results) + len(system.gpu_results)
    total_time = time.time() - start_time
    
    print(f"✅ Обработка завершена за {total_time:.2f} секунд")
    print(f"🚀 Скорость: {system.total_processed/total_time:.0f} чисел/сек")


async def main():
    """Основная функция интерактивного запуска"""
    print("🔥 ИНТЕРАКТИВНАЯ INTEL ARC СИСТЕМА КОЛЛАТЦА")
    print("="*60)
    
    try:
        # Получаем параметры от пользователя
        params = get_user_input()
        
        if params is None:
            return
        
        # Запускаем обработку
        await run_custom_system(params)
        
    except KeyboardInterrupt:
        print("\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ Неожиданная ошибка: {e}")


if __name__ == "__main__":
    asyncio.run(main())
