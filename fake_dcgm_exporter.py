import os, time, math, random
from prometheus_client import Gauge, Counter, start_http_server

PORT = int(os.getenv("DCGM_EXPORTER_PORT", "9400"))
GPU_COUNT = int(os.getenv("GPU_COUNT", "4"))
GPU_MODEL = os.getenv("GPU_MODEL", "NVIDIA H100 80GB")
HOSTNAME = os.getenv("HOSTNAME", "gpu-demo-host")
TOTAL_FB_MIB = int(os.getenv("GPU_FB_TOTAL_MIB", "81920"))
INTERVAL = float(os.getenv("GPU_SIM_INTERVAL_SECONDS", "5"))

GPU_UTIL = Gauge('DCGM_FI_DEV_GPU_UTIL', 'GPU utilization (in %).', ['gpu', 'uuid', 'device', 'Hostname'])
GPU_TEMP = Gauge('DCGM_FI_DEV_GPU_TEMP', 'GPU temperature (in C).', ['gpu', 'uuid', 'device', 'Hostname'])
POWER_USAGE = Gauge('DCGM_FI_DEV_POWER_USAGE', 'GPU power draw (in W).', ['gpu', 'uuid', 'device', 'Hostname'])
FB_USED = Gauge('DCGM_FI_DEV_FB_USED', 'Framebuffer memory used (in MiB).', ['gpu', 'uuid', 'device', 'Hostname'])
FB_FREE = Gauge('DCGM_FI_DEV_FB_FREE', 'Framebuffer memory free (in MiB).', ['gpu', 'uuid', 'device', 'Hostname'])
PCIE_TX = Counter('DCGM_FI_PROF_PCIE_TX_BYTES', 'PCIe TX bytes.', ['gpu', 'uuid', 'device', 'Hostname'])
PCIE_RX = Counter('DCGM_FI_PROF_PCIE_RX_BYTES', 'PCIe RX bytes.', ['gpu', 'uuid', 'device', 'Hostname'])
ECC_DBE = Counter('DCGM_FI_DEV_ECC_DBE_VOL_TOTAL', 'Double-bit volatile ECC errors.', ['gpu', 'uuid', 'device', 'Hostname'])

state = []
for i in range(GPU_COUNT):
    state.append({
        'gpu': str(i),
        'uuid': f'GPU-{i:02d}-SIM',
        'device': GPU_MODEL,
        'util': 35 + i * 7,
        'temp': 50 + i,
        'power': 170 + i * 10,
        'fb_used': 12000 + i * 2500,
        'pcie_tx': 0,
        'pcie_rx': 0,
        'ecc': 0,
    })

print(f'Fake DCGM exporter listening on :{PORT}/metrics for {GPU_COUNT} GPUs')
start_http_server(PORT)

while True:
    now = time.time()
    for i, s in enumerate(state):
        phase = now / 30.0 + i * 0.7
        util = max(1.0, min(99.0, 55 + 30 * math.sin(phase) + random.uniform(-4, 4)))
        fb_used = max(2048, min(TOTAL_FB_MIB, s['fb_used'] + random.uniform(-1200, 2200)))
        temp = max(35.0, min(92.0, 40 + util * 0.5 + random.uniform(-2, 2)))
        power = max(80.0, min(420.0, 110 + util * 2.8 + random.uniform(-10, 10)))
        tx_inc = max(1, int(6e7 + util * 1.6e7 + random.uniform(0, 3e7)))
        rx_inc = max(1, int(5e7 + util * 1.2e7 + random.uniform(0, 2.5e7)))
        s['fb_used'] = fb_used
        labels = dict(gpu=s['gpu'], uuid=s['uuid'], device=s['device'], Hostname=HOSTNAME)
        GPU_UTIL.labels(**labels).set(util)
        GPU_TEMP.labels(**labels).set(temp)
        POWER_USAGE.labels(**labels).set(power)
        FB_USED.labels(**labels).set(fb_used)
        FB_FREE.labels(**labels).set(TOTAL_FB_MIB - fb_used)
        PCIE_TX.labels(**labels).inc(tx_inc)
        PCIE_RX.labels(**labels).inc(rx_inc)
        if random.random() < 0.02:
            ECC_DBE.labels(**labels).inc(1)
    time.sleep(INTERVAL)
