# Historial de precios de eBay por API: precios de venta de los últimos 3 años

## Respuesta corta

Para ver el historial de precios de un producto en eBay, pide sus anuncios vendidos entre dos fechas y lee la mediana.
`GET https://barcodes.gg/api/v2/prices/sold` acepta `sold_after` y `sold_before`, hasta 3 años atrás (1.095 días).
El script de este repositorio lo hace por mes, trimestre o año, y guarda un CSV y un gráfico.

```sh
curl "https://barcodes.gg/api/v2/prices/sold?q=lego%2075192&site=es&condition=new&min_price=400&sold_after=2026-01-01&sold_before=2026-03-31" \
  -H "Authorization: Bearer TU_TOKEN" -H "Accept: application/json"
```

La [API de precios vendidos de eBay](https://barcodes.gg/ebay-sold-listings-api) es un servicio de Barcodes.gg. Es nuestra, y este repositorio también. No hace falta una cuenta de desarrollador de eBay.

## Ejemplo: cuatro productos de 2024 a 2026

Mediana de venta en ebay.com, leída el 30 de diciembre de 2026. La tabla completa está en [data/ebay-price-history-2024-2026.csv](data/ebay-price-history-2024-2026.csv).

| Producto | T1 2024 | T1 2025 | T1 2026 | T4 2026 | Cambio |
|---|---|---|---|---|---|
| Charizard ex 199, PSA 10 | 335 $ | 915 $ | 1.675 $ | 1.151,25 $ | +243,7 % |
| LEGO 75192, nuevo, desde 400 $ | 710 $ | 722,52 $ | 736,67 $ | 850 $ | +19,7 % |
| Nintendo Switch OLED, usada, desde 80 $ | 229 $ | 208,72 $ | 179,99 $ | 184,39 $ | -19,5 % |
| Air Jordan 1 Chicago Lost and Found, nuevas, desde 80 $ | 395 $ | 349,99 $ | 290 $ | 249 $ | -37,0 % |

![Mediana de venta en eBay de la carta Charizard ex 199 en PSA 10 por trimestre](charts/charizard-ex-199-psa-10.svg)

## Cómo usarlo

1. Crea una cuenta en [barcodes.gg](https://barcodes.gg/pricing). Una cuenta nueva tiene 250 llamadas de prueba durante 7 días, sin método de pago.
2. Crea un token con el permiso "Resale Prices": `export BARCODES_TOKEN=...`
3. Ejecuta el script con Python 3.8 o posterior. No necesita paquetes.

```sh
python price_history.py "nintendo switch oled" --site es --condition used --min-price 80
python price_history.py "iphone 15 pro 256gb" --site es --condition used --every month --since 2026-01 --csv historial.csv --svg grafico.svg
```

Cada periodo gasta una llamada: 12 llamadas para 3 años por trimestres.

## Qué precio cuenta con una oferta aceptada

Si el vendedor acepta una oferta, la página de eBay puede mostrar el precio pedido. El campo `price` de esta API es lo que pagó el comprador.
Ejemplo: la página de un Rolex 16610 vendido el 28 de noviembre de 2026 muestra 6.900 $. La API da 5.865 $ para la misma venta.

## Límites

- La mediana usa los 500 anuncios vendidos más recientes de cada periodo. Si un producto se vende mucho, usa `--every month`.
- El script marca los periodos con menos de 10 ventas.
- Quedan algunas piezas y accesorios en la búsqueda. Usa `--min-price`.
- No hay datos de más de 3 años. Una cuenta tiene 200 búsquedas de ventas al día. Los planes de pago empiezan en 19 EUR al mes por 6.000 llamadas.
- Si vendes en eBay y solo miras unos pocos productos, el estudio de productos (Terapeak) del Seller Hub también muestra 3 años.

Todas las opciones: [README en inglés](README.md).
