"""
PyChain Studio — Remix-like IDE for Python Smart Contracts
Run: streamlit run app.py
"""
import time
import json
import streamlit as st
from blockchain import Blockchain, Transaction
from contracts import ContractEngine, TEMPLATES

# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="PyChain Studio",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Space+Grotesk:wght@400;600;700&display=swap');

    :root {
        --primary: #6EE7B7;
        --accent: #F59E0B;
        --bg-dark: #0F172A;
        --bg-card: #1E293B;
        --border: #334155;
        --text: #E2E8F0;
        --text-muted: #94A3B8;
        --success: #34D399;
        --error: #F87171;
        --warning: #FBBF24;
    }

    .stApp { background-color: var(--bg-dark); color: var(--text); }

    /* Header */
    .chain-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0F2240 100%);
        border-bottom: 1px solid var(--border);
        padding: 1rem 1.5rem;
        margin-bottom: 1.5rem;
        border-radius: 0 0 12px 12px;
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .chain-header h1 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.8rem;
        font-weight: 700;
        background: linear-gradient(90deg, var(--primary), var(--accent));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }

    /* Cards */
    .stat-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .stat-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.8rem;
        font-weight: 600;
        color: var(--primary);
    }
    .stat-label {
        font-size: 0.78rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 0.2rem;
    }

    /* Block cards */
    .block-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-left: 3px solid var(--primary);
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.6rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
    }
    .block-index { color: var(--accent); font-weight: 600; font-size: 0.85rem; }
    .block-hash { color: var(--text-muted); word-break: break-all; }

    /* Contract cards */
    .contract-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-left: 3px solid var(--accent);
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    }
    .contract-name {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        color: var(--accent);
        font-size: 1.05rem;
    }
    .contract-addr {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        color: var(--text-muted);
        word-break: break-all;
    }

    /* Tx log */
    .tx-row {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 6px;
        padding: 0.6rem 0.9rem;
        margin-bottom: 0.4rem;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        display: flex;
        gap: 1rem;
        align-items: center;
    }

    /* Badge */
    .badge {
        display: inline-block;
        padding: 0.15rem 0.55rem;
        border-radius: 100px;
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .badge-deploy { background: #1D4ED8; color: #BFDBFE; }
    .badge-call   { background: #065F46; color: #A7F3D0; }
    .badge-transfer { background: #6B21A8; color: #E9D5FF; }

    /* Status */
    .status-ok  { color: var(--success); font-weight: 600; }
    .status-err { color: var(--error);   font-weight: 600; }

    /* Section title */
    .section-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.8rem;
        border-bottom: 1px solid var(--border);
        padding-bottom: 0.4rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #090E1A;
        border-right: 1px solid var(--border);
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #059669, #065F46);
        color: white;
        border: none;
        border-radius: 7px;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #10B981, #059669);
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
    }

    /* Code editor */
    .stTextArea textarea {
        background: #0A0E1A !important;
        color: #A5F3C0 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.82rem !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
    }

    /* Input fields */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background: var(--bg-card) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-card);
        border-radius: 10px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: var(--text-muted);
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        border-radius: 7px;
    }
    .stTabs [aria-selected="true"] {
        background: var(--bg-dark);
        color: var(--primary);
    }

    .event-pill {
        display: inline-block;
        background: #1E3A5F;
        color: #93C5FD;
        padding: 0.15rem 0.5rem;
        border-radius: 4px;
        font-size: 0.7rem;
        font-family: 'JetBrains Mono', monospace;
        margin: 0.15rem 0.1rem;
    }
</style>
""", unsafe_allow_html=True)


# ─── Session State ────────────────────────────────────────────────────────────

def init_state():
    if "blockchain" not in st.session_state:
        bc = Blockchain()
        st.session_state.blockchain = bc
        st.session_state.engine = ContractEngine(bc)
        st.session_state.accounts = {}
        st.session_state.active_account = None
        st.session_state.compile_result = None
        st.session_state.last_deploy = None
        st.session_state.call_result = None
        # Create demo accounts
        for name, addr in [
            ("Alice",   "0xAlice1234567890"),
            ("Bob",     "0xBob098765431234"),
            ("Charlie", "0xChar000111222333"),
        ]:
            bc.fund_account(addr, 500.0)
            bc.mine_pending_transactions(addr)
            st.session_state.accounts[name] = addr
        st.session_state.active_account = "Alice"

init_state()

bc: Blockchain = st.session_state.blockchain
engine: ContractEngine = st.session_state.engine


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🔗 PyChain Studio")
    st.markdown("---")

    st.markdown("### 👛 Cuentas")
    acct_name = st.selectbox(
        "Cuenta activa",
        options=list(st.session_state.accounts.keys()),
        key="acct_selector",
    )
    st.session_state.active_account = acct_name
    active_addr = st.session_state.accounts[acct_name]
    balance = bc.get_balance(active_addr)

    st.markdown(f"""
    <div style='background:#1E293B;border:1px solid #334155;border-radius:8px;padding:0.8rem;margin-top:0.5rem;'>
        <div style='font-size:0.7rem;color:#94A3B8;'>Dirección</div>
        <div style='font-family:JetBrains Mono,monospace;font-size:0.72rem;color:#6EE7B7;word-break:break-all;'>{active_addr}</div>
        <div style='margin-top:0.5rem;font-size:0.7rem;color:#94A3B8;'>Balance</div>
        <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;color:#F59E0B;font-weight:700;'>{balance:.2f} PYC</div>
    </div>
    """, unsafe_allow_html=True)

    # Add custom account
    with st.expander("➕ Nueva cuenta"):
        new_name = st.text_input("Nombre", placeholder="Mi cuenta")
        new_addr = st.text_input("Dirección (0x...)", placeholder="0xABC123...")
        if st.button("Agregar & Fondear"):
            if new_name and new_addr:
                bc.fund_account(new_addr, 200.0)
                bc.mine_pending_transactions(active_addr)
                st.session_state.accounts[new_name] = new_addr
                st.success(f"Cuenta {new_name} creada con 200 PYC")
                st.rerun()

    st.markdown("---")

    # Chain stats
    stats = bc.get_stats()
    st.markdown("### ⛓️ Red")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Bloques", stats["blocks"])
        st.metric("Pendientes", stats["pending_transactions"])
    with col2:
        st.metric("Txs", stats["total_transactions"])
        st.metric("Contratos", len(engine.list_contracts()))

    chain_ok = "🟢 Válida" if stats["is_valid"] else "🔴 Inválida"
    st.caption(f"Estado: {chain_ok}")

    if st.button("⛏️ Minar bloque pendiente"):
        result = bc.mine_pending_transactions(active_addr)
        if result:
            st.success(f"Bloque #{result.index} minado! Hash: {result.hash[:12]}...")
        else:
            st.info("No hay transacciones pendientes.")
        st.rerun()

    # Transfer
    with st.expander("💸 Transferir PYC"):
        other_accounts = {k: v for k, v in st.session_state.accounts.items() if k != acct_name}
        if other_accounts:
            to_name = st.selectbox("Destinatario", list(other_accounts.keys()))
            amount = st.number_input("Cantidad", min_value=0.1, value=10.0, step=1.0)
            if st.button("Enviar"):
                tx = Transaction(
                    sender=active_addr,
                    recipient=other_accounts[to_name],
                    amount=amount,
                    tx_type="transfer",
                )
                if bc.add_transaction(tx):
                    st.success(f"Tx pendiente: {amount} PYC → {to_name}")
                else:
                    st.error("Saldo insuficiente")


# ─── Main Content ─────────────────────────────────────────────────────────────

st.markdown("""
<div class="chain-header">
    <span style="font-size:2rem">🔗</span>
    <div>
        <h1>PyChain Studio</h1>
        <p style="margin:0;color:#64748B;font-size:0.82rem;font-family:JetBrains Mono,monospace;">
            IDE de contratos inteligentes en Python · Red local
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "📝 Editor & Deploy",
    "🔌 Interactuar",
    "🔍 Explorador",
    "📊 Dashboard",
])


# ── TAB 1: Editor ─────────────────────────────────────────────────────────────
with tab1:
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown('<div class="section-title">📝 Editor de Contrato</div>', unsafe_allow_html=True)

        # Template selector
        template = st.selectbox(
            "Plantilla",
            options=["(mantener código actual)"] + list(TEMPLATES.keys()),
            key="template_sel",
        )
        if template != "(mantener código actual)":
            st.session_state["contract_code"] = TEMPLATES[template]

        code = st.text_area(
            "Código del contrato (Python)",
            value=st.session_state.get("contract_code", TEMPLATES["Contrato Vacío"]),
            height=420,
            key="contract_editor",
            label_visibility="collapsed",
        )
        st.session_state["contract_code"] = code

        col_btns = st.columns(3)
        with col_btns[0]:
            if st.button("🔍 Compilar"):
                ok, msg, cls = engine.compile(code)
                st.session_state.compile_result = (ok, msg, cls)

        if st.session_state.compile_result:
            ok, msg, cls = st.session_state.compile_result
            if ok:
                st.success(msg)
            else:
                st.error(msg)

    with col_right:
        st.markdown('<div class="section-title">🚀 Desplegar</div>', unsafe_allow_html=True)

        # Parse constructor params
        ok, msg, cls = engine.compile(code) if code else (False, "", None)
        constructor_args = {}

        if cls:
            import inspect, textwrap
            namespace = {}
            exec(textwrap.dedent(code), namespace)
            ContractClass = namespace.get(cls)
            if ContractClass:
                sig = inspect.signature(ContractClass.__init__)
                params = [(n, p) for n, p in sig.parameters.items()
                          if n not in ("self", "args", "kwargs")]

                if params:
                    st.markdown("**Parámetros del constructor:**")
                    for param_name, param in params:
                        annotation = param.annotation
                        default = param.default

                        # Infer input type
                        if annotation == int or (default != inspect.Parameter.empty and isinstance(default, int)):
                            val = st.number_input(
                                f"{param_name} (int)",
                                value=int(default) if default != inspect.Parameter.empty else 0,
                                step=1,
                                key=f"cp_{param_name}",
                            )
                            constructor_args[param_name] = int(val)
                        elif annotation == float or (default != inspect.Parameter.empty and isinstance(default, float)):
                            val = st.number_input(
                                f"{param_name} (float)",
                                value=float(default) if default != inspect.Parameter.empty else 0.0,
                                key=f"cp_{param_name}",
                            )
                            constructor_args[param_name] = val
                        elif annotation == list or (default != inspect.Parameter.empty and isinstance(default, list)):
                            raw = st.text_input(
                                f"{param_name} (lista, separada por comas)",
                                value=",".join(str(x) for x in default) if default != inspect.Parameter.empty else "",
                                key=f"cp_{param_name}",
                            )
                            constructor_args[param_name] = [x.strip() for x in raw.split(",") if x.strip()]
                        else:
                            val = st.text_input(
                                f"{param_name} (str)",
                                value=str(default) if default != inspect.Parameter.empty else "",
                                key=f"cp_{param_name}",
                            )
                            constructor_args[param_name] = val
                else:
                    st.info("Este contrato no requiere parámetros en el constructor.")

        st.markdown(f"**Desplegador:** `{active_addr[:20]}...`")

        if st.button("🚀 Desplegar Contrato", use_container_width=True):
            if not code.strip():
                st.error("El editor está vacío.")
            else:
                ok, msg, addr = engine.deploy(code, active_addr, constructor_args)
                if ok:
                    st.success(msg)
                    st.code(addr, language="text")
                    st.session_state.last_deploy = addr
                else:
                    st.error(msg)

        # Show deployed contracts list
        contracts = engine.list_contracts()
        if contracts:
            st.markdown("---")
            st.markdown('<div class="section-title">📦 Contratos Desplegados</div>', unsafe_allow_html=True)
            for c in contracts:
                st.markdown(f"""
                <div class="contract-card">
                    <div class="contract-name">{c.name}</div>
                    <div class="contract-addr">{c.address}</div>
                    <div style='margin-top:0.4rem;font-size:0.75rem;color:#64748B;'>
                        Owner: {c.owner[:22]}... · Métodos: {len(c.get_public_methods())}
                    </div>
                </div>
                """, unsafe_allow_html=True)


# ── TAB 2: Interact ───────────────────────────────────────────────────────────
with tab2:
    contracts = engine.list_contracts()

    if not contracts:
        st.info("🚀 Primero despliega un contrato en la pestaña **Editor & Deploy**.")
    else:
        col_sel, col_inter = st.columns([1, 2])

        with col_sel:
            st.markdown('<div class="section-title">📦 Seleccionar Contrato</div>', unsafe_allow_html=True)
            contract_options = {f"{c.name} ({c.address[:10]}...)": c.address for c in contracts}
            selected_label = st.selectbox("Contrato", list(contract_options.keys()))
            selected_addr = contract_options[selected_label]
            contract = engine.get_contract(selected_addr)

            # Show state
            st.markdown('<div class="section-title" style="margin-top:1rem">📊 Estado</div>', unsafe_allow_html=True)
            state = contract.get_state()
            if state:
                for key, val in state.items():
                    if key == "events":
                        continue
                    display_val = val
                    if isinstance(val, (dict, list)):
                        display_val = json.dumps(val, indent=2, default=str)
                    st.markdown(f"""
                    <div style='background:#0F172A;border:1px solid #334155;border-radius:6px;
                         padding:0.5rem 0.8rem;margin-bottom:0.4rem;'>
                        <span style='color:#94A3B8;font-size:0.7rem;'>{key}</span><br>
                        <span style='font-family:JetBrains Mono,monospace;font-size:0.82rem;color:#6EE7B7;'>{display_val}</span>
                    </div>
                    """, unsafe_allow_html=True)

            # Show events
            events = getattr(contract._instance, "events", [])
            if events:
                st.markdown('<div class="section-title" style="margin-top:1rem">📡 Eventos</div>', unsafe_allow_html=True)
                for ev in reversed(events[-5:]):
                    ev_name = ev.get("event", "?")
                    rest = {k: v for k, v in ev.items() if k != "event"}
                    st.markdown(f'<span class="event-pill">{ev_name}</span> <span style="font-size:0.72rem;color:#64748B;">{json.dumps(rest, default=str)}</span>', unsafe_allow_html=True)

        with col_inter:
            st.markdown('<div class="section-title">⚡ Llamar Método</div>', unsafe_allow_html=True)

            methods = contract.get_public_methods()
            if methods:
                selected_method = st.selectbox("Método", methods)
                sig = contract.get_method_signature(selected_method)

                method_args = {}
                if sig:
                    params = [(n, p) for n, p in sig.parameters.items()
                              if n not in ("self",)]
                    if params:
                        st.markdown("**Argumentos:**")
                        for param_name, param in params:
                            annotation = param.annotation
                            default = param.default

                            import inspect as _inspect
                            if annotation == int:
                                val = st.number_input(f"{param_name} (int)", value=0, step=1, key=f"ma_{param_name}")
                                method_args[param_name] = int(val)
                            elif annotation == float:
                                val = st.number_input(f"{param_name} (float)", value=0.0, key=f"ma_{param_name}")
                                method_args[param_name] = val
                            elif annotation == list:
                                raw = st.text_input(f"{param_name} (lista, separada por comas)", key=f"ma_{param_name}")
                                method_args[param_name] = [x.strip() for x in raw.split(",") if x.strip()]
                            elif annotation == bool:
                                method_args[param_name] = st.checkbox(f"{param_name} (bool)", key=f"ma_{param_name}")
                            else:
                                method_args[param_name] = st.text_input(
                                    f"{param_name}",
                                    value=str(default) if default != _inspect.Parameter.empty else "",
                                    key=f"ma_{param_name}",
                                )
                    else:
                        st.caption("Este método no requiere argumentos.")

                if st.button(f"▶️ Ejecutar `{selected_method}`", use_container_width=True):
                    success, result, msg = engine.call(selected_addr, active_addr, selected_method, method_args)
                    if success:
                        st.success(msg)
                        if result is not None:
                            if isinstance(result, (dict, list)):
                                st.json(result)
                            else:
                                st.code(str(result))
                    else:
                        st.error(msg)

            # Call log
            st.markdown('<div class="section-title" style="margin-top:1.5rem">📋 Log de Llamadas</div>', unsafe_allow_html=True)
            if contract.call_log:
                for entry in reversed(contract.call_log[-10:]):
                    status_class = "status-ok" if entry["success"] else "status-err"
                    status_text = "✓" if entry["success"] else "✗"
                    ts = time.strftime("%H:%M:%S", time.localtime(entry["timestamp"]))
                    result_str = str(entry.get("result", entry.get("error", "")))[:60]
                    st.markdown(f"""
                    <div class="tx-row">
                        <span class="{status_class}">{status_text}</span>
                        <span style="color:#94A3B8">{ts}</span>
                        <span style="color:#F59E0B">{entry['method']}</span>
                        <span style="color:#64748B">{entry['caller'][:14]}...</span>
                        <span style="color:#E2E8F0">{result_str}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.caption("Sin llamadas aún.")


# ── TAB 3: Explorer ───────────────────────────────────────────────────────────
with tab3:
    col_blocks, col_txs = st.columns([1, 2])

    with col_blocks:
        st.markdown('<div class="section-title">📦 Bloques</div>', unsafe_allow_html=True)
        for block in reversed(bc.chain):
            tx_count = len(block.transactions)
            ts = time.strftime("%H:%M:%S", time.localtime(block.timestamp))
            st.markdown(f"""
            <div class="block-card">
                <div class="block-index">Bloque #{block.index}</div>
                <div style="color:#E2E8F0;font-size:0.8rem;">⏰ {ts} · 📄 {tx_count} txs</div>
                <div class="block-hash">🔑 {block.hash[:32]}...</div>
                <div style="color:#64748B;font-size:0.7rem;margin-top:0.3rem;">
                    Prev: {block.previous_hash[:16]}...
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_txs:
        st.markdown('<div class="section-title">💳 Transacciones</div>', unsafe_allow_html=True)

        # Pending
        if bc.pending_transactions:
            st.markdown("**⏳ Pendientes:**")
            for tx in bc.pending_transactions:
                ts = time.strftime("%H:%M:%S", time.localtime(tx.timestamp))
                badge_cls = f"badge-{tx.tx_type}"
                st.markdown(f"""
                <div class="tx-row" style="border-left:3px solid #F59E0B">
                    <span class="badge {badge_cls}">{tx.tx_type}</span>
                    <span style="color:#94A3B8">{ts}</span>
                    <span style="color:#6EE7B7">{tx.sender[:12]}...</span>
                    <span style="color:#64748B">→</span>
                    <span style="color:#6EE7B7">{tx.recipient[:12]}...</span>
                    {f'<span style="color:#F59E0B">{tx.amount} PYC</span>' if tx.amount > 0 else ''}
                </div>
                """, unsafe_allow_html=True)
            st.markdown("---")

        # All confirmed
        st.markdown("**✅ Confirmadas:**")
        all_txs = []
        for block in reversed(bc.chain):
            for tx in reversed(block.transactions):
                all_txs.append((block.index, tx))

        if all_txs:
            for block_idx, tx in all_txs[:30]:
                ts = time.strftime("%H:%M:%S", time.localtime(tx.timestamp))
                badge_cls = f"badge-{tx.tx_type}"
                note = ""
                if tx.data.get("method"):
                    note = f"· {tx.data['method']}()"
                elif tx.data.get("contract_name"):
                    note = f"· deploy {tx.data['contract_name']}"
                st.markdown(f"""
                <div class="tx-row">
                    <span style="color:#475569">B#{block_idx}</span>
                    <span class="badge {badge_cls}">{tx.tx_type}</span>
                    <span style="color:#94A3B8">{ts}</span>
                    <span style="color:#6EE7B7">{tx.sender[:12]}...</span>
                    <span style="color:#64748B">→</span>
                    <span style="color:#6EE7B7">{tx.recipient[:12]}...</span>
                    {f'<span style="color:#F59E0B">{tx.amount} PYC</span>' if tx.amount > 0 else ''}
                    <span style="color:#475569;font-size:0.7rem">{note}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.caption("No hay transacciones confirmadas aún.")


# ── TAB 4: Dashboard ──────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-title">📊 Estado de la Red</div>', unsafe_allow_html=True)

    stats = bc.get_stats()
    cols = st.columns(5)
    metrics = [
        ("Bloques", stats["blocks"], "⛓️"),
        ("Txs Totales", stats["total_transactions"], "💳"),
        ("Contratos", len(engine.list_contracts()), "📜"),
        ("Pendientes", stats["pending_transactions"], "⏳"),
        ("Dificultad", stats["difficulty"], "⛏️"),
    ]
    for col, (label, value, icon) in zip(cols, metrics):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size:1.5rem">{icon}</div>
                <div class="stat-value">{value}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    col_accounts, col_contracts = st.columns(2)

    with col_accounts:
        st.markdown('<div class="section-title">👛 Saldos de Cuentas</div>', unsafe_allow_html=True)
        for name, addr in st.session_state.accounts.items():
            bal = bc.get_balance(addr)
            pct = min(bal / 600, 1.0)
            bar_width = int(pct * 100)
            st.markdown(f"""
            <div style='background:#1E293B;border:1px solid #334155;border-radius:8px;
                 padding:0.8rem 1rem;margin-bottom:0.5rem;'>
                <div style='display:flex;justify-content:space-between;'>
                    <span style='font-family:Space Grotesk,sans-serif;font-weight:600;color:#E2E8F0;'>{name}</span>
                    <span style='font-family:JetBrains Mono,monospace;color:#F59E0B;font-weight:700;'>{bal:.2f} PYC</span>
                </div>
                <div style='font-family:JetBrains Mono,monospace;font-size:0.68rem;color:#475569;margin:0.3rem 0;'>{addr}</div>
                <div style='background:#0F172A;border-radius:4px;height:4px;margin-top:0.4rem;'>
                    <div style='background:linear-gradient(90deg,#6EE7B7,#3B82F6);height:4px;
                         border-radius:4px;width:{bar_width}%;'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_contracts:
        st.markdown('<div class="section-title">📜 Contratos Desplegados</div>', unsafe_allow_html=True)
        contracts = engine.list_contracts()
        if contracts:
            for c in contracts:
                ts = time.strftime("%d/%m %H:%M", time.localtime(c.deployed_at))
                methods = c.get_public_methods()
                calls = len(c.call_log)
                state_keys = len(c.get_state())
                st.markdown(f"""
                <div class="contract-card">
                    <div class="contract-name">📜 {c.name}</div>
                    <div class="contract-addr">{c.address}</div>
                    <div style='display:flex;gap:1rem;margin-top:0.5rem;font-size:0.75rem;color:#94A3B8;'>
                        <span>⚡ {len(methods)} métodos</span>
                        <span>📞 {calls} llamadas</span>
                        <span>🗄️ {state_keys} vars</span>
                        <span>🕐 {ts}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No hay contratos desplegados aún. Ve a **Editor & Deploy**.")

    # Chain visualization
    st.markdown("---")
    st.markdown('<div class="section-title">⛓️ Visualización de la Cadena</div>', unsafe_allow_html=True)

    chain_html = ""
    for i, block in enumerate(bc.chain):
        arrow = ' <span style="color:#475569;font-size:1.2rem;">→</span> ' if i < len(bc.chain) - 1 else ""
        color = "#6EE7B7" if i == 0 else "#3B82F6"
        chain_html += f"""
        <span style='display:inline-block;background:#1E293B;border:1px solid {color};
             border-radius:6px;padding:0.4rem 0.7rem;font-family:JetBrains Mono,monospace;font-size:0.72rem;'>
            <span style='color:{color};font-weight:700;'>#{block.index}</span>
            <span style='color:#64748B;'> {block.hash[:8]}...</span>
            <span style='color:#94A3B8;'> {len(block.transactions)}tx</span>
        </span>{arrow}
        """

    st.markdown(f"<div style='overflow-x:auto;white-space:nowrap;padding:0.5rem 0;'>{chain_html}</div>",
                unsafe_allow_html=True)

    # How it works
    with st.expander("ℹ️ ¿Cómo funciona PyChain?"):
        st.markdown("""
**PyChain Studio** es un simulador de blockchain y contratos inteligentes escrito completamente en Python.

#### 🔗 Blockchain
- Cada bloque contiene transacciones, un hash SHA-256 y el hash del bloque anterior
- El **Proof of Work** requiere encontrar un nonce que haga que el hash empiece con N ceros
- Las transacciones quedan pendientes hasta ser minadas

#### 📜 Contratos Inteligentes
- Los contratos son **clases Python** normales
- El motor inyecta contexto: `self.caller`, `self.owner`, `self.timestamp`
- Se despliegan con `exec()` en un sandbox y se guardan en memoria
- Cada llamada queda registrada en el log

#### 💡 Cómo usar
1. **Escribe** tu contrato en el Editor (o usa una plantilla)
2. **Compila** para verificar errores de sintaxis
3. **Despliega** con los parámetros del constructor
4. **Interactúa** llamando métodos desde la pestaña Interactuar
5. **Mina** los bloques pendientes desde el sidebar
        """)
