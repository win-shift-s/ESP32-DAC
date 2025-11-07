# # SPDX-FileCopyrightText: 2021-2025 Espressif Systems (Shanghai) CO LTD
# # SPDX-License-Identifier: CC0-1.0
# import pytest
# from pytest_embedded import Dut
# from pytest_embedded_idf.utils import idf_parametrize


# @pytest.mark.generic
# @idf_parametrize('target', ['esp32', 'esp32s2'], indirect=['target'])
# def test_dac_oneshot_example(dut: Dut) -> None:
#     res = []
#     for _ in range(10):
#         res.append(dut.expect(r'DAC channel 0 value:( +)(\d+)(.*)DAC channel 1 value:( +)(\d+)', timeout=10))

#     avg1_ch1 = 0
#     avg1_ch2 = 0
#     avg2_ch1 = 0
#     avg2_ch2 = 0

#     for val in res[0:5]:
#         avg1_ch1 = avg1_ch1 + int(val.group(2))
#         avg1_ch2 = avg1_ch2 + int(val.group(5))
#     for val in res[5:10]:
#         avg2_ch1 = avg1_ch1 + int(val.group(2))
#         avg2_ch2 = avg1_ch2 + int(val.group(5))

#     avg1_ch1 = int(avg1_ch1 / 5)
#     avg1_ch2 = int(avg1_ch2 / 5)
#     avg2_ch1 = int(avg2_ch1 / 5)
#     avg2_ch2 = int(avg2_ch2 / 5)

#     assert avg2_ch1 > avg1_ch1
#     assert avg2_ch2 > avg1_ch2

import serial
import re
import matplotlib.pyplot as plt

# UART Configuration
SERIAL_PORT = "COM3"
BAUD_RATE = 115200
TIMEOUT = 1
SAMPLE_INTERVAL_MS = 100
SAMPLE_INTERVAL_SEC = SAMPLE_INTERVAL_MS / 1000.0

# Regex to capture DAC logs
log_pattern = re.compile(r"DAC Channel 0 value: ([\d.]+) V \(([\d.]+)%\)")

dac_values = []

def read_from_esp32():
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT) as ser:
        print(f"Connected to {SERIAL_PORT} at {BAUD_RATE} baud.")
        print("Press Ctrl+C to stop logging...\n")

        try:
            while True:
                line = ser.readline().decode(errors="ignore").strip()
                if line:
                    match = log_pattern.search(line)
                    if match:
                        voltage, percent = match.groups()
                        dac_values.append(float(percent))
                        print(f"Value: {voltage} V ({percent}%)")
        except KeyboardInterrupt:
            print("\nStopped logging.")
            return dac_values

# Visualization
def plot_dac(time, values):
    plt.figure(figsize=(10, 4))
    plt.plot(time, values, label="Voltage (V)")
    plt.title("ESP32 DAC Readings")
    plt.xlabel("Time (s)")
    plt.ylabel("Voltage (V)")
    plt.legend()
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    values = read_from_esp32()
    if values:
        time_axis = [i * SAMPLE_INTERVAL_SEC for i in range(len(values))]
        plot_dac(time_axis, values)