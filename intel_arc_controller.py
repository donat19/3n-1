#!/usr/bin/env python3
"""
Контроллер Intel Arc + CPU параллельной системы Коллатца
Истинные GPU вычисления на Intel Arc + параллельный CPU
"""
import asyncio
import time
import psutil
import subprocess
from pathlib import Path
from intel_arc_parallel import IntelArcParallelSystem, IntelArcGPUComputer


class IntelArcController:
    """Контроллер для управления Intel Arc параллельной системой"""
    
    def __init__(self):
        self.data_dir = Path("intel_arc_data")
        self.cpu_count = psutil.cpu_count()
        self.memory_gb = psutil.virtual_memory().total / (1024**3)
    
    def show_system_info(self):
        """Показывает информацию о системе и Intel Arc GPU"""
        print("🔥 INTEL ARC + CPU ПАРАЛЛЕЛЬНАЯ СИСТЕМА КОЛЛАТЦА")
        print("="*80)
        
        # Системная информация
        print(f"🖥️  Система:")
        print(f"   CPU ядер: {self.cpu_count}")
        print(f"   RAM: {self.memory_gb:.1f} GB")
        print(f"   Текущая загрузка CPU: {psutil.cpu_percent(interval=1):.1f}%")
        print(f"   Свободно RAM: {psutil.virtual_memory().available / (1024**3):.1f} GB")
        
        # Intel Arc GPU информация
        print(f"\n🎮 Intel Arc GPU:")
        self._check_intel_gpu_info()
        
        print(f"\n🚀 Возможности:")
        print(f"   ✅ Истинные Intel Arc GPU вычисления")
        print(f"   ✅ Параллельные CPU потоки: {self.cpu_count}")
        print(f"   ✅ Одновременная CPU + GPU обработка")
        print(f"   ✅ Intel XPU или OpenCL поддержка")
        print(f"   ✅ Полные последовательности Коллатца")
        print(f"   ✅ Векторизованные GPU операции")
        print("="*80)
    
    def _check_intel_gpu_info(self):
        """Проверяет информацию об Intel Arc GPU"""
        try:
            # Попытка получить информацию через Intel GPU Top
            result = subprocess.run(['intel_gpu_top', '-l'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines[:5]:  # Первые 5 строк
                    if 'Intel' in line or 'Arc' in line:
                        print(f"   {line.strip()}")
            else:
                print("   Intel GPU Top недоступен")
        except:
            pass
        
        try:
            # Проверка через PyTorch Intel Extension
            import intel_extension_for_pytorch as ipex
            import torch
            if torch.xpu.is_available():
                print(f"   ✅ Intel XPU доступен")
                print(f"   Устройство: {torch.xpu.get_device_name()}")
                print(f"   Версия Intel Extension: {ipex.__version__}")
        except:
            print("   ❌ Intel XPU недоступен")
        
        try:
            # Проверка через OpenCL
            import pyopencl as cl
            platforms = cl.get_platforms()
            for platform in platforms:
                if 'intel' in platform.name.lower():
                    devices = platform.get_devices()
                    for device in devices:
                        if device.type == cl.device_type.GPU:
                            print(f"   ✅ OpenCL Intel GPU: {device.name}")
                            print(f"   Память: {device.global_mem_size // (1024*1024)} MB")
                            print(f"   Compute Units: {device.max_compute_units}")
        except:
            print("   ❌ OpenCL Intel GPU недоступен")
    
    def show_menu(self):
        """Показывает меню опций"""
        print("\n🎛️  INTEL ARC МЕНЮ:")
        print("1. 🔥 Демо Intel Arc (1,000 чисел)")
        print("2. 🚀 Средняя нагрузка (10,000 чисел)")
        print("3. 💥 Высокая нагрузка (50,000 чисел)")
        print("4. 🎯 Пользовательское количество чисел")
        print("5. 🧪 Тест Intel Arc GPU")
        print("6. ⚡ Бенчмарк CPU vs GPU")
        print("7. 📊 Анализ результатов")
        print("8. 🧹 Очистить данные")
        print("9. 👋 Выход")
    
    async def test_intel_arc(self):
        """Тестирует Intel Arc GPU"""
        print("\n🧪 ТЕСТ INTEL ARC GPU")
        print("="*50)
        
        gpu_computer = IntelArcGPUComputer()
        
        print(f"Intel Arc доступен: {gpu_computer.gpu_available}")
        print(f"Тип GPU: {gpu_computer.gpu_type}")
        
        if gpu_computer.gpu_available:
            print(f"\n🔬 Тестовое вычисление на Intel Arc...")
            
            # Тестовые числа разной сложности
            test_numbers = [27, 127, 255, 1023, 4095, 16383, 65535]
            
            try:
                start_time = time.time()
                results = gpu_computer.compute_batch(test_numbers)
                gpu_time = time.time() - start_time
                
                print(f"✅ Intel Arc тест успешен!")
                print(f"Время: {gpu_time:.4f} секунд")
                print(f"Обработано: {len(results)} чисел")
                
                # Показываем результаты
                print(f"\n📊 Результаты:")
                for result in results:
                    print(f"  {result.start_number} → {result.steps} шагов (макс: {result.max_value})")
                
                # Сравним с CPU
                print(f"\n🖥️  Сравнение с CPU...")
                from intel_arc_parallel import compute_collatz_cpu_parallel
                
                start_time = time.time()
                cpu_results = compute_collatz_cpu_parallel(test_numbers)
                cpu_time = time.time() - start_time
                
                print(f"CPU время: {cpu_time:.4f} секунд")
                if gpu_time > 0:
                    speedup = cpu_time / gpu_time
                    print(f"Intel Arc ускорение: {speedup:.1f}x быстрее")
                else:
                    print("Intel Arc мгновенно")
                
                # Проверяем корректность результатов
                print(f"\n🔍 Проверка корректности:")
                for i, (gpu_res, cpu_res) in enumerate(zip(results, cpu_results)):
                    if gpu_res.steps == cpu_res['steps'] and gpu_res.max_value == cpu_res['max_value']:
                        print(f"  ✅ {test_numbers[i]}: GPU и CPU результаты совпадают")
                    else:
                        print(f"  ❌ {test_numbers[i]}: Результаты различаются!")
                        print(f"     GPU: {gpu_res.steps} шагов, макс {gpu_res.max_value}")
                        print(f"     CPU: {cpu_res['steps']} шагов, макс {cpu_res['max_value']}")
                
            except Exception as e:
                print(f"❌ Ошибка Intel Arc теста: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"\n⚠️ Intel Arc недоступен")
            print(f"💡 Установите Intel Extension for PyTorch или настройте OpenCL")
    
    async def run_demo(self):
        """Демо режим - 1,000 чисел"""
        await self._run_system(1000, 50000, "🔥 ДЕМО INTEL ARC")
    
    async def run_medium(self):
        """Средняя нагрузка - 10,000 чисел"""
        await self._run_system(10000, 100000, "🚀 СРЕДНЯЯ НАГРУЗКА")
    
    async def run_custom(self):
        """Пользовательское количество чисел"""
        print("\n🎯 ПОЛЬЗОВАТЕЛЬСКАЯ НАГРУЗКА")
        print("="*50)
        
        # Запрашиваем количество чисел
        while True:
            try:
                count_input = input("🔢 Введите количество чисел для обработки: ").strip()
                if not count_input:
                    print("❌ Введите число!")
                    continue
                
                count = int(count_input.replace(',', '').replace(' ', ''))
                
                if count <= 0:
                    print("❌ Количество должно быть больше 0!")
                    continue
                elif count > 10_000_000:
                    print("⚠️ Очень большое число! Это может занять очень много времени.")
                    confirm = input(f"Обработать {count:,} чисел? (y/n): ")
                    if confirm.lower() != 'y':
                        continue
                
                break
                
            except ValueError:
                print("❌ Введите корректное число!")
                continue
        
        # Запрашиваем максимальное значение
        while True:
            try:
                max_input = input(f"🎲 Введите максимальное значение числа (по умолчанию {count * 10:,}): ").strip()
                
                if not max_input:
                    max_value = max(count * 10, 100000)  # По умолчанию
                    break
                
                max_value = int(max_input.replace(',', '').replace(' ', ''))
                
                if max_value <= 0:
                    print("❌ Максимальное значение должно быть больше 0!")
                    continue
                elif max_value < count:
                    print("⚠️ Максимальное значение меньше количества чисел!")
                    print("Это может привести к повторениям при генерации.")
                    confirm = input("Продолжить? (y/n): ")
                    if confirm.lower() != 'y':
                        continue
                
                break
                
            except ValueError:
                print("❌ Введите корректное число!")
                continue
        
        # Показываем итоговые настройки
        print(f"\n📋 НАСТРОЙКИ:")
        print(f"   Количество чисел: {count:,}")
        print(f"   Максимальное значение: {max_value:,}")
        
        # Оценка времени
        estimated_time = self._estimate_time(count)
        if estimated_time > 0:
            if estimated_time < 60:
                print(f"   ⏱️ Примерное время: {estimated_time:.1f} секунд")
            elif estimated_time < 3600:
                print(f"   ⏱️ Примерное время: {estimated_time/60:.1f} минут")
            else:
                print(f"   ⏱️ Примерное время: {estimated_time/3600:.1f} часов")
        
        # Финальное подтверждение
        confirm = input(f"\n🚀 Начать обработку {count:,} чисел? (y/n): ")
        if confirm.lower() != 'y':
            print("❌ Обработка отменена")
            return
        
        # Запускаем обработку
        await self._run_system(count, max_value, f"🎯 ПОЛЬЗОВАТЕЛЬСКАЯ НАГРУЗКА ({count:,} чисел)")
    
    def _estimate_time(self, count: int) -> float:
        """Оценивает время выполнения на основе предыдущих результатов"""
        try:
            # Базируемся на результатах бенчмарка: 43,231 чисел/сек для больших объемов
            base_speed = 43000  # чисел/сек
            
            if count < 1000:
                # Для малых объемов скорость ниже из-за накладных расходов
                speed = 3000
            elif count < 10000:
                speed = 15000
            else:
                speed = base_speed
            
            return count / speed
            
        except:
            return 0
    
    async def run_high(self):
        """Высокая нагрузка - 50,000 чисел"""
        print("\n💥 ВЫСОКАЯ НАГРУЗКА")
        print("⚠️ Это может занять несколько минут")
        
        confirm = input("Продолжить? (y/n): ")
        if confirm.lower() != 'y':
            return
        
        await self._run_system(50000, 500000, "💥 ВЫСОКАЯ НАГРУЗКА")
    
    async def _run_system(self, count: int, max_val: int, title: str):
        """Запускает систему с заданными параметрами"""
        print(f"\n{title}")
        print("="*50)
        
        system = IntelArcParallelSystem()
        
        print(f"🎯 Настройки:")
        print(f"   Чисел: {count:,}")
        print(f"   Макс значение: {max_val:,}")
        print(f"   CPU батч: {system.cpu_batch_size}")
        print(f"   GPU батч: {system.gpu_batch_size}")
        
        start_time = time.time()
        
        try:
            # Генерируем числа
            numbers = system.generate_numbers(count, max_val)
            
            # Обрабатываем
            await system.process_parallel_batches(numbers)
            
            # Сохраняем
            await system.save_results()
            
            total_time = time.time() - start_time
            
            print(f"\n📊 РЕЗУЛЬТАТЫ:")
            print(f"Общее время: {total_time:.2f} секунд")
            print(f"Скорость: {system.total_processed/total_time:.0f} чисел/сек")
            print(f"CPU результатов: {len(system.cpu_results):,}")
            print(f"GPU результатов: {len(system.gpu_results):,}")
            
            # Статистика производительности
            if system.gpu_computer.gpu_available and system.cpu_results and system.gpu_results:
                stats = system._calculate_statistics()
                
                print(f"\n📈 ПРОИЗВОДИТЕЛЬНОСТЬ:")
                print(f"CPU среднее время: {stats.get('avg_time_cpu', 0):.6f} сек")
                print(f"GPU среднее время: {stats.get('avg_time_gpu', 0):.6f} сек")
                print(f"Intel Arc ускорение: {stats.get('gpu_speedup', 1):.2f}x")
            
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            import traceback
            traceback.print_exc()
    
    async def run_benchmark(self):
        """Бенчмарк CPU vs Intel Arc GPU"""
        print("\n⚡ БЕНЧМАРК CPU vs INTEL ARC")
        print("="*50)
        
        # Тестовые наборы разного размера
        test_sizes = [100, 500, 1000, 2000]
        results = {}
        
        for size in test_sizes:
            print(f"\n📊 Тестирование {size:,} чисел...")
            
            system = IntelArcParallelSystem()
            numbers = system.generate_numbers(size, 50000)
            
            # Разделяем числа пополам для честного сравнения
            half = size // 2
            cpu_numbers = numbers[:half]
            gpu_numbers = numbers[half:]
            
            # CPU тест
            from intel_arc_parallel import compute_collatz_cpu_parallel
            start_time = time.time()
            cpu_results = compute_collatz_cpu_parallel(cpu_numbers)
            cpu_time = time.time() - start_time
            
            # GPU тест
            if system.gpu_computer.gpu_available:
                start_time = time.time()
                gpu_results = system.gpu_computer.compute_batch(gpu_numbers)
                gpu_time = time.time() - start_time
                
                speedup = cpu_time / gpu_time if gpu_time > 0 else float('inf')
            else:
                gpu_time = 0
                speedup = 0
            
            results[size] = {
                'cpu_time': cpu_time,
                'gpu_time': gpu_time,
                'speedup': speedup,
                'cpu_rate': len(cpu_numbers) / cpu_time,
                'gpu_rate': len(gpu_numbers) / gpu_time if gpu_time > 0 else 0
            }
            
            print(f"  CPU: {cpu_time:.4f}s ({len(cpu_numbers) / cpu_time:.0f} чисел/сек)")
            if gpu_time > 0:
                print(f"  GPU: {gpu_time:.4f}s ({len(gpu_numbers) / gpu_time:.0f} чисел/сек)")
                print(f"  Ускорение: {speedup:.2f}x")
            else:
                print(f"  GPU: недоступен")
        
        # Итоговая статистика
        print(f"\n📈 ИТОГОВАЯ СТАТИСТИКА БЕНЧМАРКА:")
        print(f"{'Размер':<8} {'CPU (сек)':<12} {'GPU (сек)':<12} {'Ускорение':<10}")
        print("-" * 45)
        for size, data in results.items():
            print(f"{size:<8} {data['cpu_time']:<12.4f} {data['gpu_time']:<12.4f} {data['speedup']:<10.2f}")
    
    async def analyze_results(self):
        """Анализирует существующие результаты"""
        combined_file = self.data_dir / "intel_arc_combined_results.json"
        
        if not combined_file.exists():
            print("❌ Файл результатов не найден. Запустите сначала вычисления.")
            return
        
        print("\n📊 АНАЛИЗ INTEL ARC РЕЗУЛЬТАТОВ")
        print("="*50)
        
        import json
        
        with open(combined_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        info = data['generation_info']
        stats = data.get('statistics', {})
        
        print(f"Всего результатов: {info['total_results']:,}")
        print(f"CPU результатов: {info['cpu_results_count']:,}")
        print(f"GPU результатов: {info['gpu_results_count']:,}")
        print(f"GPU тип: {info.get('gpu_type', 'N/A')}")
        print(f"GPU доступен: {info.get('gpu_available', False)}")
        print(f"CPU ядер использовано: {info.get('cpu_cores_used', 'N/A')}")
        print(f"Время генерации: {info['generation_time']}")
        
        if stats:
            print(f"\n📈 Детальная статистика:")
            
            # CPU статистика
            if 'avg_steps_cpu' in stats:
                print(f"CPU:")
                print(f"  Среднее шагов: {stats['avg_steps_cpu']:.1f}")
                print(f"  Макс шагов: {stats['max_steps_cpu']}")
                print(f"  Мин шагов: {stats['min_steps_cpu']}")
                print(f"  Среднее время: {stats['avg_time_cpu']:.6f} сек")
            
            # GPU статистика
            if 'avg_steps_gpu' in stats:
                print(f"Intel Arc GPU:")
                print(f"  Среднее шагов: {stats['avg_steps_gpu']:.1f}")
                print(f"  Макс шагов: {stats['max_steps_gpu']}")
                print(f"  Мин шагов: {stats['min_steps_gpu']}")
                print(f"  Среднее время: {stats['avg_time_gpu']:.6f} сек")
                
                if 'gpu_speedup' in stats:
                    print(f"  Ускорение vs CPU: {stats['gpu_speedup']:.2f}x")
        
        # Размер файлов
        file_size = combined_file.stat().st_size / (1024 * 1024)
        print(f"\nРазмер объединенного файла: {file_size:.2f} MB")
        
        # Топ сложных чисел
        if 'cpu_results' in data and data['cpu_results']:
            cpu_results = data['cpu_results']
            top_cpu = sorted(cpu_results, key=lambda x: x['steps'], reverse=True)[:5]
            
            print(f"\n🏆 ТОП-5 СЛОЖНЫХ ЧИСЕЛ (CPU):")
            for i, result in enumerate(top_cpu, 1):
                print(f"  {i}. {result['start_number']} → {result['steps']} шагов (макс: {result['max_value']})")
        
        if 'gpu_results' in data and data['gpu_results']:
            gpu_results = data['gpu_results']
            top_gpu = sorted(gpu_results, key=lambda x: x['steps'], reverse=True)[:5]
            
            print(f"\n🎮 ТОП-5 СЛОЖНЫХ ЧИСЕЛ (Intel Arc):")
            for i, result in enumerate(top_gpu, 1):
                print(f"  {i}. {result['start_number']} → {result['steps']} шагов (макс: {result['max_value']})")
    
    def clear_data(self):
        """Очищает все данные"""
        if not self.data_dir.exists():
            print("❌ Папка с данными не существует")
            return
        
        confirm = input("⚠️ Удалить ВСЕ Intel Arc данные? (yes/no): ")
        if confirm.lower() != 'yes':
            print("❌ Отмена удаления")
            return
        
        import shutil
        shutil.rmtree(self.data_dir)
        print("✅ Все данные удалены")
    
    async def run(self):
        """Основной цикл контроллера"""
        self.show_system_info()
        
        while True:
            self.show_menu()
            
            try:
                choice = input("\nВыберите опцию (1-9): ").strip()
                
                if choice == '1':
                    await self.run_demo()
                elif choice == '2':
                    await self.run_medium()
                elif choice == '3':
                    await self.run_high()
                elif choice == '4':
                    await self.run_custom()
                elif choice == '5':
                    await self.test_intel_arc()
                elif choice == '6':
                    await self.run_benchmark()
                elif choice == '7':
                    await self.analyze_results()
                elif choice == '8':
                    self.clear_data()
                elif choice == '9':
                    print("👋 До свидания!")
                    break
                else:
                    print("❌ Неверный выбор. Попробуйте снова.")
                
            except KeyboardInterrupt:
                print("\n👋 Выход по Ctrl+C")
                break
            except Exception as e:
                print(f"❌ Ошибка: {e}")


async def main():
    """Основная функция Intel Arc контроллера"""
    controller = IntelArcController()
    await controller.run()


if __name__ == "__main__":
    asyncio.run(main())
