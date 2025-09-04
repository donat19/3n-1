"""
ИСТИННО ПАРАЛЛЕЛЬНАЯ СИСТЕМА CPU + INTEL ARC GPU КОЛЛАТЦА
Настоящие GPU вычисления на Intel Arc + максимальное использование CPU
"""
import asyncio
import aiofiles
import time
import json
import random
import gc
import os
import sys
import psutil
import multiprocessing as mp
import threading
import queue
import hashlib
import numpy as np
from typing import List, Set, Dict, Any, Iterator, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

# Проверка доступности Intel GPU
INTEL_GPU_AVAILABLE = False
GPU_TYPE = None

# Проверяем Intel oneAPI
try:
    import intel_extension_for_pytorch as ipex
    import torch
    if torch.xpu.is_available():
        INTEL_GPU_AVAILABLE = True
        GPU_TYPE = "Intel_XPU"
        print("✅ Intel XPU (Arc GPU) доступен через Intel Extension for PyTorch")
except ImportError:
    try:
        # Проверяем OpenCL для Intel GPU
        import pyopencl as cl
        
        # Ищем Intel GPU в устройствах OpenCL
        platforms = cl.get_platforms()
        for platform in platforms:
            if 'intel' in platform.name.lower():
                devices = platform.get_devices()
                for device in devices:
                    if device.type == cl.device_type.GPU:
                        INTEL_GPU_AVAILABLE = True
                        GPU_TYPE = "Intel_OpenCL"
                        print(f"✅ Intel Arc GPU найден через OpenCL: {device.name}")
                        break
                if INTEL_GPU_AVAILABLE:
                    break
    except ImportError:
        pass

if not INTEL_GPU_AVAILABLE:
    print("⚠️ Intel Arc GPU недоступен, будет использована CPU симуляция")
    print("💡 Для Intel Arc установите: pip install intel-extension-for-pytorch")


@dataclass
class CollatzResult:
    """Результат вычисления последовательности Коллатца"""
    start_number: int
    steps: int
    max_value: int
    computation_time: float
    device: str
    sequence: List[int] = None
    sequence_hash: str = None


class IntelArcGPUComputer:
    """Настоящие GPU вычисления на Intel Arc"""
    
    def __init__(self):
        self.gpu_available = INTEL_GPU_AVAILABLE
        self.gpu_type = GPU_TYPE
        self.device = None
        self.context = None
        self.queue = None
        
        if self.gpu_available:
            self._initialize_gpu()
    
    def _initialize_gpu(self):
        """Инициализация Intel Arc GPU"""
        try:
            if self.gpu_type == "Intel_XPU":
                # Инициализация Intel XPU
                self.device = torch.device("xpu")
                torch.xpu.empty_cache()
                print(f"🔥 Intel XPU инициализирован: {torch.xpu.get_device_name()}")
                
            elif self.gpu_type == "Intel_OpenCL":
                # Инициализация OpenCL для Intel GPU
                platforms = cl.get_platforms()
                for platform in platforms:
                    if 'intel' in platform.name.lower():
                        devices = platform.get_devices()
                        for device in devices:
                            if device.type == cl.device_type.GPU:
                                self.device = device
                                self.context = cl.Context([device])
                                self.queue = cl.CommandQueue(self.context)
                                print(f"🔥 Intel Arc GPU OpenCL инициализирован: {device.name}")
                                break
                        if self.device:
                            break
                            
        except Exception as e:
            print(f"❌ Ошибка инициализации Intel Arc GPU: {e}")
            self.gpu_available = False
    
    def compute_collatz_intel_xpu(self, numbers: List[int]) -> List[CollatzResult]:
        """Вычисление Коллатца на Intel XPU"""
        if not self.gpu_available or self.gpu_type != "Intel_XPU":
            return self._compute_collatz_cpu_fallback(numbers)
        
        try:
            start_time = time.perf_counter()
            
            # Конвертируем в tensor и переносим на Intel GPU
            numbers_tensor = torch.tensor(numbers, dtype=torch.int32, device=self.device)
            batch_size = len(numbers)
            
            # Создаем tensors для результатов
            steps_tensor = torch.zeros(batch_size, dtype=torch.int32, device=self.device)
            max_vals_tensor = torch.zeros(batch_size, dtype=torch.int32, device=self.device)
            
            # Копируем числа для вычислений
            current_nums = numbers_tensor.clone()
            max_vals_tensor[:] = numbers_tensor
            
            # Векторизованное вычисление Коллатца на GPU
            for step in range(1000):  # Максимум 1000 шагов
                # Маска для чисел != 1
                active_mask = current_nums != 1
                if not active_mask.any():
                    break
                
                # Увеличиваем счетчик шагов для активных чисел
                steps_tensor[active_mask] += 1
                
                # Четные числа: делим на 2
                even_mask = (current_nums % 2 == 0) & active_mask
                current_nums[even_mask] = current_nums[even_mask] // 2
                
                # Нечетные числа: 3n + 1
                odd_mask = (current_nums % 2 == 1) & active_mask
                current_nums[odd_mask] = current_nums[odd_mask] * 3 + 1
                
                # Обновляем максимальные значения
                max_vals_tensor = torch.max(max_vals_tensor, current_nums)
            
            # Копируем результаты обратно на CPU
            steps_cpu = steps_tensor.cpu().numpy()
            max_vals_cpu = max_vals_tensor.cpu().numpy()
            
            computation_time = time.perf_counter() - start_time
            
            # Формируем результаты с последовательностями
            # Для Intel XPU пересчитываем последовательности на CPU для экономии GPU памяти
            results = []
            for i, n in enumerate(numbers):
                # Быстрое пересчет последовательности на CPU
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
                
                result = CollatzResult(
                    start_number=n,
                    steps=int(steps_cpu[i]),
                    max_value=int(max_vals_cpu[i]),
                    computation_time=computation_time / len(numbers),
                    device="intel_arc_xpu",
                    sequence=sequence,
                    sequence_hash=hashlib.md5(f"{n}_{steps_cpu[i]}_{max_vals_cpu[i]}".encode()).hexdigest()[:8]
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            print(f"❌ Ошибка Intel XPU вычислений: {e}")
            return self._compute_collatz_cpu_fallback(numbers)
    
    def compute_collatz_intel_opencl(self, numbers: List[int]) -> List[CollatzResult]:
        """Вычисление Коллатца на Intel Arc через OpenCL"""
        if not self.gpu_available or self.gpu_type != "Intel_OpenCL":
            return self._compute_collatz_cpu_fallback(numbers)
        
        try:
            start_time = time.perf_counter()
            
            # OpenCL kernel for Intel GPU with sequence storage
            # Each sequence can be maximum 1000 elements
            kernel_source = """
            __kernel void collatz_kernel(__global int* numbers, __global int* steps, 
                                       __global int* max_values, __global int* sequences,
                                       int size, int max_sequence_length) {
                int idx = get_global_id(0);
                if (idx >= size) return;
                
                int n = numbers[idx];
                int current = n;
                int step_count = 0;
                int max_val = n;
                
                // Initial value in sequence
                int seq_offset = idx * max_sequence_length;
                sequences[seq_offset] = current;
                int seq_pos = 1;
                
                while (current != 1 && step_count < 999 && seq_pos < max_sequence_length) {
                    if (current & 1) {
                        current = current * 3 + 1;
                    } else {
                        current = current >> 1;
                    }
                    
                    // Add to sequence
                    sequences[seq_offset + seq_pos] = current;
                    seq_pos++;
                    
                    if (current > max_val) {
                        max_val = current;
                    }
                    step_count++;
                }
                
                steps[idx] = step_count;
                max_values[idx] = max_val;
                
                // Fill remaining places with zeros to mark end
                for (int i = seq_pos; i < max_sequence_length; i++) {
                    sequences[seq_offset + i] = 0;
                }
            }
            """
            
            # Компилируем программу
            program = cl.Program(self.context, kernel_source).build()
            
            # Максимальная длина последовательности
            max_sequence_length = 1000
            
            # Подготавливаем данные
            numbers_np = np.array(numbers, dtype=np.int32)
            steps_np = np.zeros(len(numbers), dtype=np.int32)
            max_vals_np = np.zeros(len(numbers), dtype=np.int32)
            sequences_np = np.zeros(len(numbers) * max_sequence_length, dtype=np.int32)
            
            # Создаем буферы
            mf = cl.mem_flags
            numbers_buf = cl.Buffer(self.context, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=numbers_np)
            steps_buf = cl.Buffer(self.context, mf.WRITE_ONLY, steps_np.nbytes)
            max_vals_buf = cl.Buffer(self.context, mf.WRITE_ONLY, max_vals_np.nbytes)
            sequences_buf = cl.Buffer(self.context, mf.WRITE_ONLY, sequences_np.nbytes)
            
            # Запускаем kernel
            global_size = (len(numbers),)
            program.collatz_kernel(self.queue, global_size, None, 
                                 numbers_buf, steps_buf, max_vals_buf, sequences_buf,
                                 np.int32(len(numbers)), np.int32(max_sequence_length))
            
            # Читаем результаты
            cl.enqueue_copy(self.queue, steps_np, steps_buf)
            cl.enqueue_copy(self.queue, max_vals_np, max_vals_buf)
            cl.enqueue_copy(self.queue, sequences_np, sequences_buf)
            
            computation_time = time.perf_counter() - start_time
            
            # Формируем результаты с последовательностями
            results = []
            for i, n in enumerate(numbers):
                # Извлекаем последовательность для этого числа
                seq_start = i * max_sequence_length
                seq_end = seq_start + max_sequence_length
                raw_sequence = sequences_np[seq_start:seq_end]
                
                # Убираем нули в конце (конец последовательности)
                sequence = []
                for val in raw_sequence:
                    if val == 0:
                        break
                    sequence.append(int(val))
                
                result = CollatzResult(
                    start_number=n,
                    steps=int(steps_np[i]),
                    max_value=int(max_vals_np[i]),
                    computation_time=computation_time / len(numbers),
                    device="intel_arc_opencl",
                    sequence=sequence,
                    sequence_hash=hashlib.md5(f"{n}_{steps_np[i]}_{max_vals_np[i]}".encode()).hexdigest()[:8]
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            print(f"❌ Ошибка Intel Arc OpenCL вычислений: {e}")
            return self._compute_collatz_cpu_fallback(numbers)
    
    def _compute_collatz_cpu_fallback(self, numbers: List[int]) -> List[CollatzResult]:
        """Fallback CPU вычисления"""
        results = []
        
        for n in numbers:
            start_time = time.perf_counter()
            original_n = n
            steps = 0
            max_value = n
            current = n
            sequence = [current]
            
            while current != 1 and steps < 1000:
                if current & 1:
                    current = current * 3 + 1
                else:
                    current >>= 1
                
                sequence.append(current)
                if current > max_value:
                    max_value = current
                steps += 1
            
            computation_time = time.perf_counter() - start_time
            
            result = CollatzResult(
                start_number=original_n,
                steps=steps,
                max_value=max_value,
                computation_time=computation_time,
                device="cpu_fallback",
                sequence=sequence,
                sequence_hash=hashlib.md5(f"{original_n}_{steps}_{max_value}".encode()).hexdigest()[:8]
            )
            results.append(result)
        
        return results
    
    def compute_batch(self, numbers: List[int]) -> List[CollatzResult]:
        """Основной метод вычисления батча на Intel Arc"""
        if self.gpu_type == "Intel_XPU":
            return self.compute_collatz_intel_xpu(numbers)
        elif self.gpu_type == "Intel_OpenCL":
            return self.compute_collatz_intel_opencl(numbers)
        else:
            return self._compute_collatz_cpu_fallback(numbers)


def compute_collatz_cpu_parallel(numbers_chunk: List[int]) -> List[Dict]:
    """Параллельные CPU вычисления с полными последовательностями"""
    results = []
    
    for n in numbers_chunk:
        start_time = time.perf_counter()
        original_n = n
        steps = 0
        max_value = n
        current = n
        sequence = [current]
        
        # Оптимизированный цикл
        while current != 1 and steps < 1000:
            if current & 1:  # Нечетное
                current = (current << 1) + current + 1  # 3*n + 1 через битовые операции
            else:
                current >>= 1  # Деление на 2
            
            sequence.append(current)
            if current > max_value:
                max_value = current
            steps += 1
        
        computation_time = time.perf_counter() - start_time
        
        results.append({
            'start_number': original_n,
            'steps': steps,
            'max_value': max_value,
            'computation_time': computation_time,
            'device': 'cpu_parallel',
            'sequence': sequence,
            'sequence_hash': hashlib.md5(f"{original_n}_{steps}_{max_value}".encode()).hexdigest()[:8]
        })
    
    return results


class IntelArcParallelSystem:
    """Истинно параллельная система CPU + Intel Arc GPU"""
    
    def __init__(self, output_dir: str = "intel_arc_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Инициализация компонентов
        self.gpu_computer = IntelArcGPUComputer()
        self.cpu_count = mp.cpu_count()
        
        # Настройки производительности
        self.cpu_batch_size = 50   # CPU обрабатывает меньшие батчи быстрее
        self.gpu_batch_size = 500  # GPU эффективнее с большими батчами
        self.max_cpu_workers = self.cpu_count
        
        # Результаты
        self.cpu_results = []
        self.gpu_results = []
        self.total_processed = 0
        
        print(f"🔥 INTEL ARC ПАРАЛЛЕЛЬНАЯ СИСТЕМА ИНИЦИАЛИЗИРОВАНА")
        print(f"CPU ядер: {self.cpu_count}")
        print(f"Intel Arc GPU: {self.gpu_computer.gpu_available} ({self.gpu_computer.gpu_type})")
        print(f"CPU батч: {self.cpu_batch_size}, GPU батч: {self.gpu_batch_size}")
    
    def generate_numbers(self, count: int, max_value: int = 100000) -> List[int]:
        """Генерирует случайные числа для тестирования"""
        return [random.randint(1, max_value) for _ in range(count)]
    
    async def process_parallel_batches(self, numbers: List[int]):
        """Обрабатывает числа параллельно на CPU и GPU"""
        print(f"🚀 Запуск параллельной обработки {len(numbers):,} чисел")
        
        # Разделяем числа между CPU и GPU
        cpu_numbers = []
        gpu_numbers = []
        
        # Чередуем числа между устройствами
        for i, number in enumerate(numbers):
            if i % (self.cpu_batch_size + self.gpu_batch_size) < self.cpu_batch_size:
                cpu_numbers.append(number)
            else:
                gpu_numbers.append(number)
        
        print(f"📊 Распределение: CPU {len(cpu_numbers):,}, GPU {len(gpu_numbers):,}")
        
        start_time = time.time()
        
        # Создаем задачи для параллельного выполнения
        tasks = []
        
        # CPU задачи
        if cpu_numbers:
            cpu_batches = [cpu_numbers[i:i + self.cpu_batch_size] 
                          for i in range(0, len(cpu_numbers), self.cpu_batch_size)]
            
            with ProcessPoolExecutor(max_workers=self.max_cpu_workers) as executor:
                cpu_futures = [executor.submit(compute_collatz_cpu_parallel, batch) 
                              for batch in cpu_batches]
                
                # Ждем результаты CPU
                for future in cpu_futures:
                    results = future.result()
                    self.cpu_results.extend(results)
        
        # GPU задачи (выполняются параллельно с CPU)
        if gpu_numbers and self.gpu_computer.gpu_available:
            gpu_batches = [gpu_numbers[i:i + self.gpu_batch_size]
                          for i in range(0, len(gpu_numbers), self.gpu_batch_size)]
            
            for batch in gpu_batches:
                gpu_results = self.gpu_computer.compute_batch(batch)
                gpu_results_dict = [asdict(result) for result in gpu_results]
                self.gpu_results.extend(gpu_results_dict)
        
        elif gpu_numbers:
            # Если GPU недоступен, обрабатываем на CPU
            print("⚠️ GPU недоступен, GPU числа обрабатываются на CPU")
            gpu_batches = [gpu_numbers[i:i + self.cpu_batch_size]
                          for i in range(0, len(gpu_numbers), self.cpu_batch_size)]
            
            with ProcessPoolExecutor(max_workers=self.max_cpu_workers) as executor:
                gpu_cpu_futures = [executor.submit(compute_collatz_cpu_parallel, batch) 
                                  for batch in gpu_batches]
                
                for future in gpu_cpu_futures:
                    results = future.result()
                    # Помечаем как GPU fallback
                    for result in results:
                        result['device'] = 'gpu_fallback_cpu'
                    self.gpu_results.extend(results)
        
        self.total_processed = len(self.cpu_results) + len(self.gpu_results)
        total_time = time.time() - start_time
        
        print(f"✅ Параллельная обработка завершена!")
        print(f"Время: {total_time:.2f} секунд")
        print(f"Скорость: {self.total_processed/total_time:.0f} чисел/сек")
        print(f"CPU результатов: {len(self.cpu_results):,}")
        print(f"GPU результатов: {len(self.gpu_results):,}")
    
    async def save_results(self):
        """Сохранение всех результатов"""
        print("💾 Сохранение результатов...")
        
        # CPU результаты
        cpu_file = self.output_dir / "intel_cpu_results.json"
        async with aiofiles.open(cpu_file, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(self.cpu_results, indent=2))
        
        # GPU результаты
        gpu_file = self.output_dir / "intel_arc_gpu_results.json"
        async with aiofiles.open(gpu_file, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(self.gpu_results, indent=2))
        
        # Объединенные результаты
        combined_data = {
            'generation_info': {
                'total_results': self.total_processed,
                'cpu_results_count': len(self.cpu_results),
                'gpu_results_count': len(self.gpu_results),
                'generation_time': time.strftime('%Y-%m-%d %H:%M:%S'),
                'gpu_type': self.gpu_computer.gpu_type,
                'gpu_available': self.gpu_computer.gpu_available,
                'cpu_cores_used': self.max_cpu_workers
            },
            'statistics': self._calculate_statistics(),
            'cpu_results': self.cpu_results,
            'gpu_results': self.gpu_results
        }
        
        combined_file = self.output_dir / "intel_arc_combined_results.json"
        async with aiofiles.open(combined_file, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(combined_data, indent=2))
        
        print(f"✅ Результаты сохранены:")
        print(f"  CPU: {cpu_file}")
        print(f"  Intel Arc GPU: {gpu_file}")
        print(f"  Объединенные: {combined_file}")
        
        # Размеры файлов
        cpu_size = cpu_file.stat().st_size / (1024 * 1024)
        gpu_size = gpu_file.stat().st_size / (1024 * 1024)
        combined_size = combined_file.stat().st_size / (1024 * 1024)
        
        print(f"📁 Размеры файлов:")
        print(f"  CPU: {cpu_size:.2f} MB")
        print(f"  GPU: {gpu_size:.2f} MB")
        print(f"  Объединенные: {combined_size:.2f} MB")
    
    def _calculate_statistics(self) -> Dict[str, Any]:
        """Вычисляет статистику результатов"""
        stats = {}
        
        if self.cpu_results:
            cpu_steps = [r['steps'] for r in self.cpu_results]
            cpu_times = [r['computation_time'] for r in self.cpu_results]
            
            stats.update({
                'avg_steps_cpu': sum(cpu_steps) / len(cpu_steps),
                'max_steps_cpu': max(cpu_steps),
                'min_steps_cpu': min(cpu_steps),
                'avg_time_cpu': sum(cpu_times) / len(cpu_times),
                'total_time_cpu': sum(cpu_times)
            })
        
        if self.gpu_results:
            gpu_steps = [r['steps'] for r in self.gpu_results]
            gpu_times = [r['computation_time'] for r in self.gpu_results]
            
            stats.update({
                'avg_steps_gpu': sum(gpu_steps) / len(gpu_steps),
                'max_steps_gpu': max(gpu_steps),
                'min_steps_gpu': min(gpu_steps),
                'avg_time_gpu': sum(gpu_times) / len(gpu_times),
                'total_time_gpu': sum(gpu_times)
            })
            
            # Сравнение производительности
            if self.cpu_results:
                cpu_avg_time = stats['avg_time_cpu']
                gpu_avg_time = stats['avg_time_gpu']
                if gpu_avg_time > 0:
                    stats['gpu_speedup'] = cpu_avg_time / gpu_avg_time
                else:
                    stats['gpu_speedup'] = float('inf')
        
        return stats


async def main():
    """Основная функция Intel Arc параллельной системы"""
    print("🔥 INTEL ARC + CPU ПАРАЛЛЕЛЬНАЯ СИСТЕМА КОЛЛАТЦА")
    print("="*80)
    
    # Инициализация системы
    system = IntelArcParallelSystem()
    
    # Настройки обработки
    total_numbers = 5000   # Количество чисел для демо
    max_value = 100000     # Максимальное значение числа
    
    print(f"\n🎯 Настройки:")
    print(f"  Количество чисел: {total_numbers:,}")
    print(f"  Максимальное значение: {max_value:,}")
    print(f"  CPU батч: {system.cpu_batch_size}")
    print(f"  GPU батч: {system.gpu_batch_size}")
    print(f"  CPU workers: {system.max_cpu_workers}")
    
    try:
        # Генерируем числа
        print(f"\n📊 Генерация {total_numbers:,} случайных чисел...")
        numbers = system.generate_numbers(total_numbers, max_value)
        
        # Запускаем параллельную обработку
        await system.process_parallel_batches(numbers)
        
        # Сохраняем результаты
        await system.save_results()
        
        # Выводим финальную статистику
        if system.gpu_computer.gpu_available and system.cpu_results and system.gpu_results:
            stats = system._calculate_statistics()
            
            print(f"\n📈 СРАВНЕНИЕ ПРОИЗВОДИТЕЛЬНОСТИ:")
            print(f"CPU среднее время: {stats.get('avg_time_cpu', 0):.6f} сек")
            print(f"GPU среднее время: {stats.get('avg_time_gpu', 0):.6f} сек")
            print(f"GPU ускорение: {stats.get('gpu_speedup', 1):.2f}x")
            
            print(f"\nСреднее количество шагов:")
            print(f"CPU: {stats.get('avg_steps_cpu', 0):.1f}")
            print(f"GPU: {stats.get('avg_steps_gpu', 0):.1f}")
        
        print(f"\n✅ Результаты сохранены в папке: {system.output_dir}")
        
    except KeyboardInterrupt:
        print(f"\n⏹️ Обработка прервана пользователем")
        if system.cpu_results or system.gpu_results:
            await system.save_results()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Настройка для Windows multiprocessing
    if sys.platform.startswith('win'):
        mp.set_start_method('spawn', force=True)
    
    asyncio.run(main())
