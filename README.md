# Crypto Scanner

Script en Python para escanear criptomonedas con cambio porcentual positivo en 24h usando la API pública de CoinGecko.

## Requisitos

- Python 3.10+
- Dependencias de `requirements.txt`

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración

Edita `config.json`:

- `vs_currency`: moneda de referencia (`usd`, `eur`, etc.)
- `min_change_24h`: cambio mínimo en 24h para filtrar
- `max_market_cap_rank`: máximo ranking por market cap
- `per_page`: cantidad de monedas a consultar

## Uso

```bash
python scanner.py --config config.json
```

## Ejemplo de salida

```text
==============================================================================
Crypto Scanner | currency=USD | min_change_24h=5.0% | max_rank=100
==============================================================================
#12   DOGE     Dogecoin               0.1721 USD      6.11%
#28   AVAX     Avalanche              38.4200 USD      5.48%
------------------------------------------------------------------------------
Matches: 2
```
