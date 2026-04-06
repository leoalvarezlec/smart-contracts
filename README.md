# 🔗 PyChain Studio

IDE de contratos inteligentes en Python — similar a Remix para Ethereum, pero con Python puro y desplegado en Streamlit.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?style=flat-square&logo=streamlit)

## ✨ Características

- **⛓️ Blockchain en Python** — bloques, proof of work (SHA-256), transacciones
- **📜 Contratos Inteligentes** — escribe clases Python como contratos con estado persistente
- **🚀 Deploy & Interact** — despliega contratos y llama sus métodos visualmente
- **🔍 Explorador** — inspecciona bloques, transacciones y estado de contratos
- **👛 Cuentas** — múltiples cuentas con balances en PYC (PyChain Coin)
- **⛏️ Minar** — mina bloques pendientes con Proof of Work

## 🛠️ Instalación local

```bash
# 1. Clona el repo
git clone https://github.com/TU_USUARIO/pychain-studio.git
cd pychain-studio

# 2. Instala dependencias (solo Streamlit)
pip install -r requirements.txt

# 3. Ejecuta la app
streamlit run app.py
```

## 🚀 Deploy en Streamlit Cloud (GitHub)

1. **Sube el proyecto a GitHub:**
   ```bash
   git init
   git add .
   git commit -m "🔗 PyChain Studio inicial"
   git remote add origin https://github.com/TU_USUARIO/pychain-studio.git
   git push -u origin main
   ```

2. **Abre [share.streamlit.io](https://share.streamlit.io)**

3. **Conecta tu cuenta de GitHub**

4. **Selecciona el repositorio** → Branch: `main` → Main file: `app.py`

5. **Haz clic en Deploy** ✅

¡Listo! Streamlit Cloud instalará las dependencias automáticamente usando `requirements.txt`.

## 📁 Estructura del proyecto

```
pychain-studio/
├── app.py           # App Streamlit (UI principal)
├── blockchain.py    # Motor blockchain (bloques, PoW, transacciones)
├── contracts.py     # Motor de contratos inteligentes + plantillas
├── requirements.txt # Solo necesita streamlit
└── README.md
```

## 📜 Escribir un Contrato

Los contratos son clases Python normales. El motor inyecta automáticamente:

- `self.caller` — dirección de quien llama
- `self.owner` — dirección del deployer
- `self.timestamp` — timestamp de la llamada
- `self.address` — dirección del contrato

```python
class MiToken:
    def __init__(self, nombre: str, supply: int):
        self.nombre = nombre
        self.balances = {self.owner: supply}
        self.eventos = []

    def transferir(self, a: str, cantidad: int) -> bool:
        if self.balances.get(self.caller, 0) < cantidad:
            raise Exception("Saldo insuficiente")
        self.balances[self.caller] -= cantidad
        self.balances[a] = self.balances.get(a, 0) + cantidad
        self.eventos.append({"evento": "Transfer", "de": self.caller, "a": a})
        return True

    def balance_de(self, cuenta: str) -> int:
        return self.balances.get(cuenta, 0)
```

## 📋 Plantillas incluidas

| Plantilla | Descripción |
|-----------|-------------|
| Token ERC-20 | Token fungible con transfer y mint |
| Votación | Sistema de votación con registro de votantes |
| Subasta | Subasta pública con pujas y tiempo límite |
| Contrato Vacío | Punto de partida para contratos propios |

## ⚠️ Notas

- La blockchain es **local e in-memory** (se reinicia con cada sesión)
- Para persistencia real, extiende `Blockchain` con serialización JSON/SQLite
- Los contratos se ejecutan con `exec()` — no usar en producción con código no confiable

## 📄 Licencia

MIT
