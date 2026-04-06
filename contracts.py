"""
PyContracts - Python Smart Contract Engine
Allows writing, deploying and interacting with Python-based smart contracts
"""
import hashlib
import time
import inspect
import textwrap
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field


# ─── Contract Templates ──────────────────────────────────────────────────────

TEMPLATES = {
    "Token ERC-20": '''\
class Token:
    """
    Token ERC-20 simple en Python.
    Un contrato de token fungible básico.
    """
    def __init__(self, name: str, symbol: str, total_supply: int):
        self.name = name
        self.symbol = symbol
        self.total_supply = total_supply
        self.balances = {self.owner: total_supply}
        self.allowances = {}
        self.events = []

    def balance_of(self, account: str) -> int:
        """Retorna el balance de una cuenta."""
        return self.balances.get(account, 0)

    def transfer(self, to: str, amount: int) -> bool:
        """Transfiere tokens al destinatario."""
        sender = self.caller
        if self.balances.get(sender, 0) < amount:
            raise Exception("Saldo insuficiente")
        self.balances[sender] = self.balances.get(sender, 0) - amount
        self.balances[to] = self.balances.get(to, 0) + amount
        self.events.append({"event": "Transfer", "from": sender, "to": to, "amount": amount})
        return True

    def mint(self, to: str, amount: int) -> bool:
        """Solo el dueño puede crear nuevos tokens."""
        if self.caller != self.owner:
            raise Exception("Solo el propietario puede mintear")
        self.balances[to] = self.balances.get(to, 0) + amount
        self.total_supply += amount
        self.events.append({"event": "Mint", "to": to, "amount": amount})
        return True

    def get_info(self) -> dict:
        """Retorna información del token."""
        return {
            "name": self.name,
            "symbol": self.symbol,
            "total_supply": self.total_supply
        }
''',

    "Votación": '''\
class Voting:
    """
    Contrato de votación descentralizada.
    Los votantes registrados pueden votar por candidatos.
    """
    def __init__(self, candidates: list):
        self.candidates = {c: 0 for c in candidates}
        self.voters = {}     # address -> bool (ya votó)
        self.registered = {} # address -> bool (registrado)
        self.active = True
        self.events = []

    def register_voter(self, voter: str) -> bool:
        """El dueño registra votantes."""
        if self.caller != self.owner:
            raise Exception("Solo el propietario puede registrar")
        self.registered[voter] = True
        self.events.append({"event": "VoterRegistered", "voter": voter})
        return True

    def vote(self, candidate: str) -> bool:
        """Emite un voto por un candidato."""
        if not self.active:
            raise Exception("La votación está cerrada")
        if not self.registered.get(self.caller, False):
            raise Exception("Votante no registrado")
        if self.voters.get(self.caller, False):
            raise Exception("Ya votaste")
        if candidate not in self.candidates:
            raise Exception("Candidato inválido")
        self.candidates[candidate] += 1
        self.voters[self.caller] = True
        self.events.append({"event": "Voted", "voter": self.caller, "candidate": candidate})
        return True

    def get_results(self) -> dict:
        """Retorna los resultados actuales."""
        return dict(self.candidates)

    def end_voting(self) -> str:
        """Cierra la votación y retorna el ganador."""
        if self.caller != self.owner:
            raise Exception("Solo el propietario puede cerrar")
        self.active = False
        winner = max(self.candidates, key=self.candidates.get)
        self.events.append({"event": "VotingEnded", "winner": winner})
        return winner
''',

    "Subasta": '''\
class Auction:
    """
    Contrato de subasta pública.
    Los participantes hacen pujas y el mayor postor gana.
    """
    def __init__(self, item: str, min_bid: float, duration_seconds: int = 300):
        self.item = item
        self.min_bid = min_bid
        self.end_time = self.timestamp + duration_seconds
        self.highest_bidder = None
        self.highest_bid = 0.0
        self.bids = {}
        self.ended = False
        self.events = []

    def bid(self, amount: float) -> bool:
        """Realiza una puja."""
        if self.ended:
            raise Exception("La subasta terminó")
        if self.timestamp > self.end_time:
            raise Exception("La subasta expiró")
        if amount < self.min_bid:
            raise Exception(f"La puja mínima es {self.min_bid}")
        if amount <= self.highest_bid:
            raise Exception(f"La puja debe superar {self.highest_bid}")
        self.bids[self.caller] = amount
        self.highest_bidder = self.caller
        self.highest_bid = amount
        self.events.append({"event": "NewBid", "bidder": self.caller, "amount": amount})
        return True

    def get_status(self) -> dict:
        """Estado actual de la subasta."""
        return {
            "item": self.item,
            "highest_bidder": self.highest_bidder,
            "highest_bid": self.highest_bid,
            "ended": self.ended,
            "total_bids": len(self.bids)
        }

    def end_auction(self) -> dict:
        """Finaliza la subasta."""
        if self.caller != self.owner:
            raise Exception("Solo el propietario puede finalizar")
        self.ended = True
        result = {"winner": self.highest_bidder, "winning_bid": self.highest_bid}
        self.events.append({"event": "AuctionEnded", **result})
        return result
''',

    "Contrato Vacío": '''\
class MyContract:
    """
    Mi contrato inteligente personalizado.
    Escribe aquí tu lógica.
    """
    def __init__(self):
        self.data = {}
        self.events = []

    def set_value(self, key: str, value) -> bool:
        """Guarda un valor en el contrato."""
        self.data[key] = value
        self.events.append({"event": "ValueSet", "key": key, "value": value})
        return True

    def get_value(self, key: str):
        """Lee un valor del contrato."""
        return self.data.get(key)

    def get_all(self) -> dict:
        """Retorna todos los datos."""
        return dict(self.data)
''',
}


# ─── Contract Runtime ─────────────────────────────────────────────────────────

@dataclass
class ContractInstance:
    address: str
    name: str
    source_code: str
    owner: str
    deployed_at: float = field(default_factory=time.time)
    state: Dict[str, Any] = field(default_factory=dict)
    call_log: List[Dict] = field(default_factory=list)
    _instance: Any = field(default=None, repr=False)

    def get_public_methods(self) -> List[str]:
        if self._instance is None:
            return []
        methods = []
        for name, method in inspect.getmembers(self._instance, predicate=inspect.ismethod):
            if not name.startswith("_"):
                methods.append(name)
        return methods

    def get_method_signature(self, method_name: str) -> Optional[inspect.Signature]:
        if self._instance is None:
            return None
        method = getattr(self._instance, method_name, None)
        if method:
            return inspect.signature(method)
        return None

    def get_state(self) -> dict:
        if self._instance is None:
            return {}
        state = {}
        for attr in vars(self._instance):
            if not attr.startswith("_") and attr not in ("caller", "owner", "timestamp"):
                val = getattr(self._instance, attr, None)
                if not callable(val):
                    state[attr] = val
        return state


class ContractEngine:
    def __init__(self, blockchain):
        self.blockchain = blockchain
        self.contracts: Dict[str, ContractInstance] = {}

    def _generate_address(self, owner: str, name: str) -> str:
        data = f"{owner}{name}{time.time()}"
        return "0x" + hashlib.sha256(data.encode()).hexdigest()[:40]

    def compile(self, source_code: str) -> Tuple[bool, str, Optional[str]]:
        """
        'Compila' el contrato Python.
        Returns: (success, message, class_name)
        """
        try:
            # Dedent and check syntax
            code = textwrap.dedent(source_code)
            compile(code, "<contract>", "exec")

            # Extract class name
            namespace = {}
            exec(code, namespace)
            classes = [k for k, v in namespace.items()
                       if isinstance(v, type) and not k.startswith("_")]
            if not classes:
                return False, "No se encontró ninguna clase en el contrato.", None
            return True, f"✅ Compilado exitosamente. Clase: {classes[0]}", classes[0]
        except SyntaxError as e:
            return False, f"❌ Error de sintaxis en línea {e.lineno}: {e.msg}", None
        except Exception as e:
            return False, f"❌ Error: {str(e)}", None

    def deploy(self, source_code: str, owner: str, constructor_args: Dict = None) -> Tuple[bool, str, Optional[str]]:
        """
        Despliega un contrato en la blockchain.
        Returns: (success, message, contract_address)
        """
        success, msg, class_name = self.compile(source_code)
        if not success:
            return False, msg, None

        try:
            code = textwrap.dedent(source_code)
            namespace = {}
            exec(code, namespace)
            ContractClass = namespace[class_name]

            # Inject context into __init__ via subclassing
            address = self._generate_address(owner, class_name)

            # Create instance with injected context
            instance = self._create_instance(ContractClass, owner, address, constructor_args or {})

            contract = ContractInstance(
                address=address,
                name=class_name,
                source_code=source_code,
                owner=owner,
                _instance=instance,
            )

            self.contracts[address] = contract

            # Register deploy transaction
            from blockchain import Transaction
            tx = Transaction(
                sender=owner,
                recipient=address,
                amount=0,
                tx_type="deploy",
                data={"contract_name": class_name, "address": address},
            )
            self.blockchain.pending_transactions.append(tx)

            return True, f"✅ Contrato `{class_name}` desplegado.", address

        except TypeError as e:
            return False, f"❌ Error en constructor: {str(e)}", None
        except Exception as e:
            return False, f"❌ Error al desplegar: {str(e)}", None

    def _create_instance(self, ContractClass, owner: str, address: str, init_args: dict):
        """Creates an instance injecting owner, caller, timestamp as attributes."""

        class WrappedContract(ContractClass):
            pass

        # Inject context
        sig = inspect.signature(ContractClass.__init__)
        params = list(sig.parameters.keys())[1:]  # skip self

        args = [init_args.get(p) for p in params if p in init_args]
        kwargs = {p: init_args[p] for p in params if p in init_args}

        try:
            instance = ContractClass.__new__(WrappedContract)
            instance.owner = owner
            instance.caller = owner
            instance.timestamp = time.time()
            instance.address = address
            ContractClass.__init__(instance, **kwargs)
        except Exception:
            # Try positional
            instance = ContractClass.__new__(WrappedContract)
            instance.owner = owner
            instance.caller = owner
            instance.timestamp = time.time()
            instance.address = address
            ContractClass.__init__(instance, *args)

        return instance

    def call(self, contract_address: str, caller: str, method_name: str,
             args: Dict = None) -> Tuple[bool, Any, str]:
        """
        Llama a un método de un contrato desplegado.
        Returns: (success, result, message)
        """
        if contract_address not in self.contracts:
            return False, None, "❌ Contrato no encontrado."

        contract = self.contracts[contract_address]
        instance = contract._instance

        if not hasattr(instance, method_name):
            return False, None, f"❌ Método `{method_name}` no existe."

        method = getattr(instance, method_name)
        if not callable(method):
            return False, None, f"❌ `{method_name}` no es un método."

        try:
            # Update caller context
            instance.caller = caller
            instance.timestamp = time.time()

            # Call with args
            args = args or {}
            result = method(**args)

            # Log the call
            log_entry = {
                "timestamp": time.time(),
                "caller": caller,
                "method": method_name,
                "args": args,
                "result": result,
                "success": True,
            }
            contract.call_log.append(log_entry)

            # Register transaction
            from blockchain import Transaction
            tx = Transaction(
                sender=caller,
                recipient=contract_address,
                amount=0,
                tx_type="call",
                data={"method": method_name, "args": args},
            )
            self.blockchain.pending_transactions.append(tx)

            return True, result, f"✅ `{method_name}` ejecutado correctamente."

        except Exception as e:
            log_entry = {
                "timestamp": time.time(),
                "caller": caller,
                "method": method_name,
                "args": args,
                "result": None,
                "success": False,
                "error": str(e),
            }
            contract.call_log.append(log_entry)
            return False, None, f"❌ Error: {str(e)}"

    def get_contract(self, address: str) -> Optional[ContractInstance]:
        return self.contracts.get(address)

    def list_contracts(self) -> List[ContractInstance]:
        return list(self.contracts.values())
