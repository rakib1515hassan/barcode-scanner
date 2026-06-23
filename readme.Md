# Barcode Scanner — Complete Notes

---

## Barcode Scanner কি?

Barcode Scanner একটি input device যা barcode (কালো-সাদা দাগের pattern) পড়ে সেটিকে text/number এ convert করে computer এ পাঠায়।

**Barcode এর ধরন:**
| Type | উদাহরণ | ব্যবহার |
|------|---------|---------|
| 1D Barcode | EAN-13, UPC-A, Code128 | পণ্যের গায়ে, বই |
| 2D Barcode | QR Code, Data Matrix | URL, payment, tracking |

---

## কিভাবে কাজ করে?

### USB Barcode Scanner (HID Mode)
- PC তে plug করলে **keyboard device** হিসেবে ধরা পড়ে
- Barcode scan করলে সে digits গুলো টাইপ করে তারপর **Enter** চাপে
- কোনো driver লাগে না, কোনো special library লাগে না
- যেকোনো input field এ focus থাকলে সেখানে data চলে যায়

### Serial/COM Port Scanner
- USB-to-Serial adapter দিয়ে connect হয়
- `pyserial` library দিয়ে Python এ পড়তে হয়

### Scanner এর ভেতরে কি হয়?
```
Barcode (আলো) → Sensor/Camera → Decoder chip → Keyboard signal → PC
```

---

## Python (Standalone) দিয়ে Barcode পড়া

### USB HID Scanner (সবচেয়ে সহজ)
```python
# কোনো package লাগে না
while True:
    barcode = input("Scan: ")
    print(f"Barcode: {barcode}")
```

### Serial Scanner (pyserial)
```bash
pip install pyserial
```
```python
import serial

ser = serial.Serial('COM3', baudrate=9600, timeout=1)

while True:
    data = ser.readline().decode('utf-8').strip()
    if data:
        print(f"Barcode: {data}")
```

---

## Django এর সাথে Barcode Scanner

### পদ্ধতি ১ — Browser Input Field (সবচেয়ে প্রচলিত)

Scanner যেহেতু keyboard এর মতো কাজ করে, browser এর input field এ focus দিলেই scan হয়।

**HTML Template:**
```html
<!-- templates/pos/scan.html -->
<input
  type="text"
  id="barcode-input"
  name="barcode"
  autofocus
  autocomplete="off"
  placeholder="Scan barcode..."
/>
```

**JavaScript (auto-submit on scan):**
```javascript
const input = document.getElementById('barcode-input');

input.addEventListener('keydown', function (e) {
  if (e.key === 'Enter' && this.value.trim() !== '') {
    fetchProduct(this.value.trim());
    this.value = '';
  }
});

function fetchProduct(barcode) {
  fetch(`/api/product/${barcode}/`)
    .then(res => res.json())
    .then(data => console.log(data));
}
```

---

### পদ্ধতি ২ — Django REST API Endpoint

**urls.py:**
```python
from django.urls import path
from . import views

urlpatterns = [
    path('api/product/<str:barcode>/', views.get_product_by_barcode),
]
```

**views.py:**
```python
from django.http import JsonResponse
from .models import Product

def get_product_by_barcode(request, barcode):
    try:
        product = Product.objects.get(barcode=barcode)
        return JsonResponse({
            'id': product.id,
            'name': product.name,
            'price': str(product.price),
            'stock': product.stock,
        })
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)
```

**models.py:**
```python
from django.db import models

class Product(models.Model):
    barcode = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name} ({self.barcode})"
```

---

### পদ্ধতি ৩ — Django + Python Serial (Server-side scanning)

Scanner যদি server এর সাথে directly connected থাকে:

```bash
pip install pyserial djangorestframework
```

```python
# management/commands/listen_scanner.py
import serial
import requests
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        ser = serial.Serial('COM3', 9600, timeout=1)
        self.stdout.write("Listening for barcodes...")

        while True:
            line = ser.readline().decode('utf-8').strip()
            if line:
                self.stdout.write(f"Scanned: {line}")
                # API call বা DB query করতে পারো এখানে
```

```bash
python manage.py listen_scanner
```

---

## Next.js এর সাথে Barcode Scanner

### পদ্ধতি ১ — Input Field (USB HID Scanner)

**components/BarcodeScanner.tsx:**
```tsx
'use client';

import { useRef, useEffect } from 'react';

interface Props {
  onScan: (barcode: string) => void;
}

export default function BarcodeScanner({ onScan }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      const value = e.currentTarget.value.trim();
      if (value) {
        onScan(value);
        e.currentTarget.value = '';
      }
    }
  };

  return (
    <input
      ref={inputRef}
      type="text"
      onKeyDown={handleKeyDown}
      autoComplete="off"
      placeholder="Scan barcode..."
      className="border p-2 rounded w-full"
    />
  );
}
```

**Page এ ব্যবহার:**
```tsx
// app/pos/page.tsx
'use client';

import { useState } from 'react';
import BarcodeScanner from '@/components/BarcodeScanner';

export default function POSPage() {
  const [product, setProduct] = useState(null);

  const handleScan = async (barcode: string) => {
    const res = await fetch(`/api/product/${barcode}`);
    const data = await res.json();
    setProduct(data);
  };

  return (
    <div>
      <BarcodeScanner onScan={handleScan} />
      {product && <div>{product.name} — {product.price} টাকা</div>}
    </div>
  );
}
```

---

### পদ্ধতি ২ — Next.js API Route (Backend)

**app/api/product/[barcode]/route.ts:**
```typescript
import { NextRequest, NextResponse } from 'next/server';

export async function GET(
  request: NextRequest,
  { params }: { params: { barcode: string } }
) {
  const { barcode } = params;

  // Database থেকে product খোঁজো (Prisma/Drizzle/etc)
  const product = await db.product.findUnique({
    where: { barcode },
  });

  if (!product) {
    return NextResponse.json({ error: 'Product not found' }, { status: 404 });
  }

  return NextResponse.json(product);
}
```

---

### পদ্ধতি ৩ — Global Barcode Listener (Background scanning)

যেকোনো page এ থাকুক, scan হলে catch করবে:

```tsx
// hooks/useBarcodeScanner.ts
'use client';

import { useEffect } from 'react';

export function useBarcodeScanner(onScan: (barcode: string) => void) {
  useEffect(() => {
    let buffer = '';
    let timer: NodeJS.Timeout;

    const handleKeyPress = (e: KeyboardEvent) => {
      if (e.key === 'Enter') {
        if (buffer.length > 3) onScan(buffer);
        buffer = '';
        return;
      }
      buffer += e.key;
      clearTimeout(timer);
      // ৩০০ms এর মধ্যে input না আসলে buffer clear
      timer = setTimeout(() => { buffer = ''; }, 300);
    };

    window.addEventListener('keypress', handleKeyPress);
    return () => window.removeEventListener('keypress', handleKeyPress);
  }, [onScan]);
}
```

**যেকোনো component এ:**
```tsx
useBarcodeScanner((barcode) => {
  console.log('Scanned:', barcode);
});
```

---

## Quick Comparison

| বিষয় | Django | Next.js |
|-------|--------|---------|
| Backend API | `views.py` + `urls.py` | `app/api/route.ts` |
| Frontend Input | HTML + vanilla JS | React component / custom hook |
| Serial Scanner | `pyserial` + management command | Node.js `serialport` package |
| সহজ deployment | হ্যাঁ | হ্যাঁ |

---

## সাধারণ সমস্যা ও সমাধান

| সমস্যা | কারণ | সমাধান |
|--------|------|---------|
| Bengali digits আসছে | Windows input language Bengali | `str.maketrans()` দিয়ে convert করো |
| Scan হচ্ছে না | Input field এ focus নেই | `autofocus` বা `.focus()` দাও |
| Double scan হচ্ছে | Enter key দুইবার trigger | debounce বা flag দিয়ে handle করো |
| Serial port খুলছে না | Wrong COM port | Device Manager এ COM port চেক করো |
