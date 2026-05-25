"""
================================================================================
SISTEMA INTEGRAL DE GESTIÓN DE CLIENTES, SERVICIOS Y RESERVAS
Software FJ - Fase 4: Programación Orientada a Objetos
Universidad Nacional Abierta y a Distancia (UNAD)
Curso: Programación 213023
================================================================================

Este sistema implementa:
- Clases abstractas y herencia
- Polimorfismo y métodos sobrecargados
- Encapsulación estricta de datos
- Manejo avanzado de excepciones personalizadas
- Logging de eventos y errores
- Simulación de operaciones sin base de datos

Autor: [Heidy Tatiana Cuervo Cabanzo]
Fecha:24 Mayo 2026
"""

import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Dict, Any
import traceback


# ============================================================
# 1. EXCEPCIONES PERSONALIZADAS
# ============================================================

class SoftwareFJException(Exception):
    """Excepción base para todo el sistema Software FJ"""
    def __init__(self, mensaje: str, codigo_error: str = "ERR_GENERAL"):
        self.mensaje = mensaje
        self.codigo_error = codigo_error
        self.fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        super().__init__(self.mensaje)
    
    def __str__(self):
        return f"[{self.codigo_error}] {self.fecha_hora} - {self.mensaje}"


class ClienteInvalidoException(SoftwareFJException):
    """Excepción para errores en validación de clientes"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_CLIENTE")


class ServicioNoDisponibleException(SoftwareFJException):
    """Excepción cuando un servicio no está disponible"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_SERVICIO")


class ReservaInvalidaException(SoftwareFJException):
    """Excepción para errores en reservas"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_RESERVA")


class CalculoException(SoftwareFJException):
    """Excepción para errores en cálculos"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_CALCULO")


class ParametroFaltanteException(SoftwareFJException):
    """Excepción cuando faltan parámetros obligatorios"""
    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_PARAMETRO")


# ============================================================
# 2. SISTEMA DE LOGS
# ============================================================

class Logger:
    """Clase para registrar todos los eventos y errores del sistema.
    
    Implementa el patrón Singleton para mantener un único archivo de log
    durante toda la ejecución del programa.
    """
    
    def __init__(self, archivo_log: str = "logs_software_fj.txt"):
        # Inicializa el logger con un archivo de registro
        self.archivo_log = archivo_log
        self._inicializar_archivo()
    
    def _inicializar_archivo(self):
        """Crea o verifica el archivo de logs con encabezado de sesión."""
        try:
            with open(self.archivo_log, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*60}\n")
                f.write(f"INICIO DE SESIÓN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"{'='*60}\n")
        except Exception as e:
            print(f"Advertencia: No se pudo inicializar el log: {e}")
    
    def registrar(self, tipo: str, mensaje: str, detalle: str = ""):
        """Registra un evento en el archivo de logs.
        
        Args:
            tipo: Tipo de evento (ERROR, EVENTO, ÉXITO)
            mensaje: Descripción del evento
            detalle: Información adicional (opcional)
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.archivo_log, 'a', encoding='utf-8') as f:
                f.write(f"[{timestamp}] [{tipo}] {mensaje}\n")
                if detalle:
                    f.write(f"  Detalle: {detalle}\n")
                f.write("-" * 50 + "\n")
        except Exception as e:
            print(f"Error crítico al escribir log: {e}")
    
    def log_error(self, excepcion: Exception, contexto: str = ""):
        """Registra un error con su traza completa del stack.
        
        Args:
            excepcion: La excepción ocurrida
            contexto: Descripción del contexto donde ocurrió
        """
        traza = traceback.format_exc()
        mensaje = f"{contexto}: {str(excepcion)}" if contexto else str(excepcion)
        self.registrar("ERROR", mensaje, traza)
    
    def log_evento(self, mensaje: str):
        """Registra un evento normal del sistema."""
        self.registrar("EVENTO", mensaje)
    
    def log_exito(self, mensaje: str):
        """Registra una operación exitosa."""
        self.registrar("ÉXITO", mensaje)


# ============================================================
# 3. CLASE ABSTRACTA BASE - EntidadSistema
# ============================================================

class EntidadSistema(ABC):
    """Clase abstracta base para todas las entidades del sistema.
    
    Define la interfaz común que deben implementar todas las entidades.
    Implementa el principio de abstracción al definir métodos que las
    subclases concretas deben implementar.
    
    Attributes:
        __identificador: ID único de la entidad (privado)
        __fecha_creacion: Fecha de creación automática
        __activo: Estado activo/inactivo de la entidad
    """
    
    def __init__(self, identificador: str):
        # Encapsulación: atributo privado con doble guión bajo
        self.__identificador = identificador
        self.__fecha_creacion = datetime.now()
        self.__activo = True
    
    # Propiedades para acceso controlado (encapsulación)
    @property
    def identificador(self) -> str:
        """Obtiene el identificador único de la entidad."""
        return self.__identificador
    
    @property
    def fecha_creacion(self) -> datetime:
        """Obtiene la fecha de creación de la entidad."""
        return self.__fecha_creacion
    
    @property
    def activo(self) -> bool:
        """Obtiene el estado activo de la entidad."""
        return self.__activo
    
    @activo.setter
    def activo(self, valor: bool):
        """Establece el estado activo de la entidad."""
        self.__activo = valor
    
    @abstractmethod
    def validar(self) -> bool:
        """Método abstracto para validar la entidad.
        
        Cada subclase debe implementar sus propias reglas de validación.
        """
        pass
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Método abstracto para convertir la entidad a diccionario.
        
        Permite la serialización de datos para exportación.
        """
        pass
    
    def __str__(self) -> str:
        return f"Entidad {self.__identificador} - Activo: {self.__activo}"


# ============================================================
# 4. CLASE CLIENTE
# ============================================================

class Cliente(EntidadSistema):
    """Clase Cliente con validaciones robustas y encapsulación de datos personales.
    
    Hereda de EntidadSistema e implementa validaciones estrictas para
    todos los datos personales. Los atributos son privados y solo accesibles
    mediante propiedades con validación.
    
    Attributes:
        __nombre: Nombre completo del cliente
        __email: Correo electrónico validado
        __telefono: Teléfono solo numérico
        __documento: Documento de identidad
        __tipo_cliente: Categoría (regular, premium, empresarial)
        __reservas: Historial de reservas del cliente
    """
    
    def __init__(self, identificador: str, nombre: str, email: str, 
                 telefono: str, documento: str, tipo_cliente: str = "regular"):
        # Llama al constructor de la clase padre (abstracción)
        super().__init__(identificador)
        
        # Atributos privados (encapsulación estricta de datos personales)
        self.__nombre = None
        self.__email = None
        self.__telefono = None
        self.__documento = None
        self.__tipo_cliente = None
        self.__reservas: List['Reserva'] = []
        
        # Validación en constructor con manejo de excepciones
        try:
            self.nombre = nombre
            self.email = email
            self.telefono = telefono
            self.documento = documento
            self.tipo_cliente = tipo_cliente
        except Exception as e:
            # Encadenamiento de excepciones: preserva la causa original
            raise ClienteInvalidoException(f"Error al crear cliente: {str(e)}") from e
    
    # === PROPIEDADES CON VALIDACIONES ===
    
    @property
    def nombre(self) -> str:
        """Obtiene el nombre del cliente."""
        return self.__nombre
    
    @nombre.setter
    def nombre(self, valor: str):
        """Establece el nombre con validación de longitud mínima."""
        if not valor or not isinstance(valor, str):
            raise ClienteInvalidoException("El nombre no puede estar vacío")
        if len(valor.strip()) < 2:
            raise ClienteInvalidoException("El nombre debe tener al menos 2 caracteres")
        self.__nombre = valor.strip()
    
    @property
    def email(self) -> str:
        """Obtiene el email del cliente."""
        return self.__email
    
    @email.setter
    def email(self, valor: str):
        """Establece el email con validación de formato."""
        if not valor or "@" not in valor or "." not in valor:
            raise ClienteInvalidoException(f"Email inválido: {valor}")
        self.__email = valor.strip().lower()
    
    @property
    def telefono(self) -> str:
        """Obtiene el teléfono del cliente."""
        return self.__telefono
    
    @telefono.setter
    def telefono(self, valor: str):
        """Establece el teléfono con validación numérica."""
        if not valor or not valor.isdigit() or len(valor) < 7:
            raise ClienteInvalidoException(f"Teléfono inválido: {valor}")
        self.__telefono = valor
    
    @property
    def documento(self) -> str:
        """Obtiene el documento de identidad."""
        return self.__documento
    
    @documento.setter
    def documento(self, valor: str):
        """Establece el documento con validación numérica."""
        if not valor or not valor.isdigit() or len(valor) < 5:
            raise ClienteInvalidoException(f"Documento inválido: {valor}")
        self.__documento = valor
    
    @property
    def tipo_cliente(self) -> str:
        """Obtiene el tipo de cliente."""
        return self.__tipo_cliente
    
    @tipo_cliente.setter
    def tipo_cliente(self, valor: str):
        """Establece el tipo con validación de valores permitidos."""
        tipos_validos = ["regular", "premium", "empresarial"]
        if valor.lower() not in tipos_validos:
            raise ClienteInvalidoException(
                f"Tipo de cliente inválido. Debe ser: {tipos_validos}"
            )
        self.__tipo_cliente = valor.lower()
    
    @property
    def reservas(self) -> List['Reserva']:
        """Obtiene copia del historial de reservas (encapsulación)."""
        return self.__reservas.copy()
    
    def agregar_reserva(self, reserva: 'Reserva'):
        """Agrega una reserva al historial del cliente."""
        self.__reservas.append(reserva)
    
    def validar(self) -> bool:
        """Valida que todos los campos del cliente sean correctos."""
        try:
            return all([
                self.nombre and len(self.nombre) >= 2,
                self.email and "@" in self.email,
                self.telefono and self.telefono.isdigit(),
                self.documento and self.documento.isdigit(),
                self.tipo_cliente in ["regular", "premium", "empresarial"]
            ])
        except Exception:
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el cliente a diccionario para serialización."""
        return {
            "identificador": self.identificador,
            "nombre": self.nombre,
            "email": self.email,
            "telefono": self.telefono,
            "documento": self.documento,
            "tipo_cliente": self.tipo_cliente,
            "activo": self.activo,
            "num_reservas": len(self.__reservas)
        }
    
    def __str__(self) -> str:
        return f"Cliente {self.identificador}: {self.nombre} ({self.tipo_cliente})"


# ============================================================
# 5. CLASE ABSTRACTA SERVICIO
# ============================================================

class Servicio(EntidadSistema):
    """Clase abstracta base para todos los servicios de Software FJ.
    
    Implementa polimorfismo y métodos sobrecargados para cálculo de costos.
    Cada servicio especializado hereda de esta clase y sobrescribe
    los métodos según sus características específicas.
    
    Attributes:
        __nombre: Nombre del servicio
        __descripcion: Descripción detallada
        __costo_base: Costo base por unidad de tiempo
        __disponible: Disponibilidad actual
        __reservas_activas: Lista de reservas en curso
    """
    
    def __init__(self, identificador: str, nombre: str, descripcion: str, 
                 costo_base: float, disponible: bool = True):
        super().__init__(identificador)
        self.__nombre = nombre
        self.__descripcion = descripcion
        self.__costo_base = costo_base
        self.__disponible = disponible
        self.__reservas_activas: List['Reserva'] = []
    
    @property
    def nombre(self) -> str:
        return self.__nombre
    
    @property
    def descripcion(self) -> str:
        return self.__descripcion
    
    @property
    def costo_base(self) -> float:
        return self.__costo_base
    
    @costo_base.setter
    def costo_base(self, valor: float):
        if valor < 0:
            raise CalculoException("El costo base no puede ser negativo")
        self.__costo_base = valor
    
    @property
    def disponible(self) -> bool:
        return self.__disponible
    
    @disponible.setter
    def disponible(self, valor: bool):
        self.__disponible = valor
    
    @property
    def reservas_activas(self) -> List['Reserva']:
        return self.__reservas_activas.copy()
    
    def agregar_reserva_activa(self, reserva: 'Reserva'):
        self.__reservas_activas.append(reserva)
    
    def remover_reserva_activa(self, reserva: 'Reserva'):
        if reserva in self.__reservas_activas:
            self.__reservas_activas.remove(reserva)
    
    # === MÉTODOS SOBRECARGADOS (Polimorfismo de sobrecarga) ===
    # En Python no existe sobrecarga nativa, pero se simula con
    # parámetros opcionales y se documentan las variantes
    
    def calcular_costo_final(self, duracion_horas: float = 1.0, 
                             impuesto: float = 0.19, 
                             descuento: float = 0.0) -> float:
        """Calcula el costo final del servicio.
        
        Este método implementa sobrecarga conceptual con variantes:
        - Variante 1: calcular_costo() -> costo base
        - Variante 2: calcular_costo(duracion) -> costo * duración
        - Variante 3: calcular_costo(duracion, impuesto) -> con impuestos
        - Variante 4: calcular_costo(duracion, impuesto, descuento) -> con descuento
        
        Args:
            duracion_horas: Duración del servicio en horas
            impuesto: Porcentaje de impuesto (0.0 - 1.0)
            descuento: Porcentaje de descuento (0.0 - 1.0)
        
        Returns:
            float: Costo total calculado
        """
        try:
            if duracion_horas <= 0:
                raise CalculoException("La duración debe ser mayor a 0 horas")
            if impuesto < 0 or impuesto > 1:
                raise CalculoException("El impuesto debe estar entre 0 y 1")
            if descuento < 0 or descuento > 1:
                raise CalculoException("El descuento debe estar entre 0 y 1")
            
            subtotal = self.__costo_base * duracion_horas
            total_impuestos = subtotal * impuesto
            total_descuento = subtotal * descuento
            
            return subtotal + total_impuestos - total_descuento
        except Exception as e:
            raise CalculoException(f"Error en cálculo de costo final: {e}") from e
    
    @abstractmethod
    def describir_servicio(self) -> str:
        """Método polimórfico: cada servicio describe sus características.
        
        Las subclases deben implementar este método para mostrar
        información específica de cada tipo de servicio.
        """
        pass
    
    @abstractmethod
    def validar_parametros(self, **kwargs) -> bool:
        """Método polimórfico: valida parámetros específicos del servicio.
        
        Cada tipo de servicio tiene requisitos diferentes que se
        validan mediante este método.
        """
        pass
    
    def validar(self) -> bool:
        """Valida los datos básicos del servicio."""
        return self.__costo_base >= 0 and self.__nombre and self.__descripcion
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el servicio a diccionario."""
        return {
            "identificador": self.identificador,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "costo_base": self.costo_base,
            "disponible": self.disponible,
            "tipo": self.__class__.__name__,
            "reservas_activas": len(self.__reservas_activas)
        }
    
    def __str__(self) -> str:
        return f"Servicio {self.identificador}: {self.nombre} (${self.costo_base})"


# ============================================================
# 5.1 SERVICIO ESPECIALIZADO: Reserva de Salas
# ============================================================

class ServicioSala(Servicio):
    """Servicio especializado: Reserva de salas de reuniones.
    
    Hereda de Servicio e implementa características específicas:
    - Capacidad máxima de personas
    - Equipamiento disponible
    - Costo adicional por uso intensivo (>50% capacidad)
    """
    
    def __init__(self, identificador: str, nombre: str, descripcion: str,
                 costo_base: float, capacidad: int, equipamiento: List[str] = None,
                 ubicacion: str = ""):
        super().__init__(identificador, nombre, descripcion, costo_base)
        self.__capacidad = capacidad
        self.__equipamiento = equipamiento or []
        self.__ubicacion = ubicacion
    
    @property
    def capacidad(self) -> int:
        return self.__capacidad
    
    @property
    def equipamiento(self) -> List[str]:
        return self.__equipamiento.copy()
    
    @property
    def ubicacion(self) -> str:
        return self.__ubicacion
    
    def describir_servicio(self) -> str:
        """Implementación polimórfica de descripción de sala."""
        equipos = ", ".join(self.__equipamiento) if self.__equipamiento else "Ninguno"
        return (f"SALA DE REUNIONES: {self.nombre}\n"
                f"  Ubicación: {self.__ubicacion}\n"
                f"  Capacidad: {self.__capacidad} personas\n"
                f"  Equipamiento: {equipos}\n"
                f"  Costo por hora: ${self.costo_base}")
    
    def validar_parametros(self, **kwargs) -> bool:
        """Valida parámetros específicos para reserva de sala.
        
        Args:
            num_personas: Número de asistentes (debe ser <= capacidad)
        """
        num_personas = kwargs.get('num_personas', 0)
        if num_personas > self.__capacidad:
            raise ServicioNoDisponibleException(
                f"Capacidad excedida. Máximo: {self.__capacidad}, Solicitado: {num_personas}"
            )
        return True
    
    def calcular_costo_final(self, duracion_horas: float = 1.0, 
                             impuesto: float = 0.19, 
                             descuento: float = 0.0,
                             num_personas: int = 1) -> float:
        """Sobrescribe para incluir costo adicional por persona extra.
        
        Si el número de personas excede el 50% de la capacidad,
        se aplica un recargo del 10%.
        """
        try:
            base = super().calcular_costo_final(duracion_horas, impuesto, descuento)
            if num_personas > self.__capacidad / 2:
                base *= 1.1  # 10% adicional por uso intensivo
            return base
        except Exception as e:
            raise CalculoException(f"Error calculando costo de sala: {e}") from e
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "capacidad": self.__capacidad,
            "equipamiento": self.__equipamiento,
            "ubicacion": self.__ubicacion
        })
        return data


# ============================================================
# 5.2 SERVICIO ESPECIALIZADO: Alquiler de Equipos
# ============================================================

class ServicioEquipo(Servicio):
    """Servicio especializado: Alquiler de equipos tecnológicos.
    
    Hereda de Servicio e implementa características específicas:
    - Tipo de equipo, marca y modelo
    - Estado del equipo (nuevo, usado, reacondicionado)
    - Seguro opcional
    - Restricción de días según estado
    """
    
    def __init__(self, identificador: str, nombre: str, descripcion: str,
                 costo_base: float, tipo_equipo: str, marca: str,
                 modelo: str, estado: str = "nuevo"):
        super().__init__(identificador, nombre, descripcion, costo_base)
        self.__tipo_equipo = tipo_equipo
        self.__marca = marca
        self.__modelo = modelo
        self.__estado = estado
    
    @property
    def tipo_equipo(self) -> str:
        return self.__tipo_equipo
    
    @property
    def marca(self) -> str:
        return self.__marca
    
    @property
    def modelo(self) -> str:
        return self.__modelo
    
    @property
    def estado(self) -> str:
        return self.__estado
    
    @estado.setter
    def estado(self, valor: str):
        estados_validos = ["nuevo", "usado", "reacondicionado"]
        if valor not in estados_validos:
            raise ServicioNoDisponibleException(f"Estado inválido. Opciones: {estados_validos}")
        self.__estado = valor
    
    def describir_servicio(self) -> str:
        """Implementación polimórfica de descripción de equipo."""
        return (f"ALQUILER DE EQUIPO: {self.nombre}\n"
                f"  Tipo: {self.__tipo_equipo}\n"
                f"  Marca/Modelo: {self.__marca} {self.__modelo}\n"
                f"  Estado: {self.__estado}\n"
                f"  Costo por día: ${self.costo_base}")
    
    def validar_parametros(self, **kwargs) -> bool:
        """Valida parámetros específicos para alquiler de equipo.
        
        Args:
            dias: Días de alquiler (debe ser > 0)
        """
        dias = kwargs.get('dias', 0)
        if dias <= 0:
            raise ParametroFaltanteException("Debe especificar días de alquiler válidos")
        if dias > 30 and self.__estado != "nuevo":
            raise ServicioNoDisponibleException("Equipos usados solo por máximo 30 días")
        return True
    
    def calcular_costo_final(self, duracion_horas: float = 24.0, 
                             impuesto: float = 0.19, 
                             descuento: float = 0.0,
                             seguro: bool = False) -> float:
        """Sobrescribe para incluir seguro opcional.
        
        El seguro agrega un 15% al costo total.
        """
        try:
            dias = duracion_horas / 24
            base = self.costo_base * dias
            if seguro:
                base += base * 0.15
            total = base * (1 + impuesto) * (1 - descuento)
            return round(total, 2)
        except Exception as e:
            raise CalculoException(f"Error calculando costo de equipo: {e}") from e
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "tipo_equipo": self.__tipo_equipo,
            "marca": self.__marca,
            "modelo": self.__modelo,
            "estado": self.__estado
        })
        return data


# ============================================================
# 5.3 SERVICIO ESPECIALIZADO: Asesorías Especializadas
# ============================================================

class ServicioAsesoria(Servicio):
    """Servicio especializado: Asesorías y consultoría técnica.
    
    Hereda de Servicio e implementa características específicas:
    - Área de especialidad
    - Nivel del experto (junior, senior, experto)
    - Modalidad (virtual, presencial)
    - Materiales adicionales
    """
    
    def __init__(self, identificador: str, nombre: str, descripcion: str,
                 costo_base: float, area_especialidad: str, 
                 nivel_experto: str = "senior", modalidad: str = "virtual"):
        super().__init__(identificador, nombre, descripcion, costo_base)
        self.__area_especialidad = area_especialidad
        self.__nivel_experto = nivel_experto
        self.__modalidad = modalidad
    
    @property
    def area_especialidad(self) -> str:
        return self.__area_especialidad
    
    @property
    def nivel_experto(self) -> str:
        return self.__nivel_experto
    
    @property
    def modalidad(self) -> str:
        return self.__modalidad
    
    def describir_servicio(self) -> str:
        """Implementación polimórfica de descripción de asesoría."""
        return (f"ASESORÍA ESPECIALIZADA: {self.nombre}\n"
                f"  Área: {self.__area_especialidad}\n"
                f"  Nivel del experto: {self.__nivel_experto}\n"
                f"  Modalidad: {self.__modalidad}\n"
                f"  Costo por hora: ${self.costo_base}")
    
    def validar_parametros(self, **kwargs) -> bool:
        """Valida parámetros específicos para asesoría.
        
        Args:
            tema: Tema de la asesoría (obligatorio, mínimo 5 caracteres)
        """
        tema = kwargs.get('tema', '')
        if not tema:
            raise ParametroFaltanteException("Debe especificar el tema de la asesoría")
        if len(tema) < 5:
            raise ParametroFaltanteException("El tema debe tener al menos 5 caracteres")
        return True
    
    def calcular_costo_final(self, duracion_horas: float = 1.0, 
                             impuesto: float = 0.19, 
                             descuento: float = 0.0,
                             materiales: bool = False) -> float:
        """Sobrescribe para incluir materiales y nivel del experto.
        
        El costo se multiplica según el nivel:
        - Junior: x1.0
        - Senior: x1.5
        - Experto: x2.0
        
        Los materiales agregan $50,000 fijos.
        """
        try:
            multiplicador_nivel = {"junior": 1.0, "senior": 1.5, "experto": 2.0}
            factor = multiplicador_nivel.get(self.__nivel_experto, 1.0)
            
            base = self.costo_base * duracion_horas * factor
            if materiales:
                base += 50000
            
            total = base * (1 + impuesto) * (1 - descuento)
            return round(total, 2)
        except Exception as e:
            raise CalculoException(f"Error calculando costo de asesoría: {e}") from e
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "area_especialidad": self.__area_especialidad,
            "nivel_experto": self.__nivel_experto,
            "modalidad": self.__modalidad
        })
        return data


# ============================================================
# 6. CLASE RESERVA
# ============================================================

class Reserva(EntidadSistema):
    """Clase Reserva que integra cliente, servicio, duración y estado.
    
    Implementa el flujo completo de una reserva:
    - Creación -> Confirmación -> En Proceso -> Completada/Cancelada
    
    Cada transición de estado tiene validaciones y manejo de excepciones.
    
    Attributes:
        ESTADOS: Lista de estados válidos de una reserva
        __cliente: Cliente asociado
        __servicio: Servicio reservado
        __duracion_horas: Duración en horas
        __estado: Estado actual
        __costo_total: Costo calculado
    """
    
    ESTADOS = ["pendiente", "confirmada", "en_proceso", "completada", "cancelada"]
    
    def __init__(self, identificador: str, cliente: Cliente, servicio: Servicio,
                 duracion_horas: float, fecha_inicio: str = None):
        super().__init__(identificador)
        self.__cliente = cliente
        self.__servicio = servicio
        self.__duracion_horas = duracion_horas
        self.__fecha_inicio = fecha_inicio or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.__estado = "pendiente"
        self.__costo_total = 0.0
        self.__notas = ""
        self.__parametros_adicionales: Dict[str, Any] = {}
        
        # Validación inmediata al crear
        self._validar_reserva_inicial()
    
    def _validar_reserva_inicial(self):
        """Valida los datos básicos de la reserva al crearla."""
        if not self.__cliente or not isinstance(self.__cliente, Cliente):
            raise ReservaInvalidaException("Cliente inválido o no especificado")
        if not self.__servicio or not isinstance(self.__servicio, Servicio):
            raise ReservaInvalidaException("Servicio inválido o no especificado")
        if self.__duracion_horas <= 0:
            raise ReservaInvalidaException("La duración debe ser mayor a 0 horas")
        if not self.__servicio.disponible:
            raise ServicioNoDisponibleException(
                f"El servicio {self.__servicio.nombre} no está disponible"
            )
    
    # === PROPIEDADES ===
    
    @property
    def cliente(self) -> Cliente:
        return self.__cliente
    
    @property
    def servicio(self) -> Servicio:
        return self.__servicio
    
    @property
    def duracion_horas(self) -> float:
        return self.__duracion_horas
    
    @property
    def estado(self) -> str:
        return self.__estado
    
    @property
    def costo_total(self) -> float:
        return self.__costo_total
    
    @property
    def fecha_inicio(self) -> str:
        return self.__fecha_inicio
    
    @property
    def notas(self) -> str:
        return self.__notas
    
    @notas.setter
    def notas(self, valor: str):
        self.__notas = valor
    
    def agregar_parametro(self, clave: str, valor: Any):
        """Agrega parámetros adicionales específicos del servicio."""
        self.__parametros_adicionales[clave] = valor
    
    def obtener_parametro(self, clave: str) -> Any:
        """Obtiene un parámetro adicional."""
        return self.__parametros_adicionales.get(clave)
    
    # === MÉTODOS DE PROCESAMIENTO ===
    
    def confirmar(self) -> bool:
        """Confirma la reserva con manejo completo de excepciones.
        
        Implementa try/except/else/finally para demostrar
        el manejo avanzado de excepciones requerido.
        
        Returns:
            bool: True si se confirmó exitosamente
        """
        try:
            try:
                if self.__estado != "pendiente":
                    raise ReservaInvalidaException(
                        f"No se puede confirmar una reserva en estado: {self.__estado}"
                    )
                
                # Validar parámetros específicos del servicio (polimorfismo)
                self.__servicio.validar_parametros(**self.__parametros_adicionales)
                
            except (ReservaInvalidaException, ServicioNoDisponibleException) as e:
                # Encadenamiento de excepciones: preserva la causa original
                raise ReservaInvalidaException(f"Confirmación fallida: {e}") from e
            else:
                # Bloque else: solo se ejecuta si NO hay excepciones
                self.__estado = "confirmada"
                
                # Calcular costo según el tipo de servicio (polimorfismo)
                self._calcular_costo()
                
                # Agregar a las listas del cliente y servicio
                self.__cliente.agregar_reserva(self)
                self.__servicio.agregar_reserva_activa(self)
                
                return True
            finally:
                # Bloque finally: siempre se ejecuta
                pass
                
        except Exception as e:
            raise ReservaInvalidaException(f"Error inesperado al confirmar: {e}") from e
    
    def cancelar(self, motivo: str = "") -> bool:
        """Cancela la reserva con política de penalización.
        
        Si la reserva estaba confirmada, aplica penalización del 10%.
        
        Args:
            motivo: Razón de la cancelación
        
        Returns:
            bool: True si se canceló exitosamente
        """
        try:
            if self.__estado in ["completada", "cancelada"]:
                raise ReservaInvalidaException(
                    f"No se puede cancelar una reserva {self.__estado}"
                )
            
            estado_anterior = self.__estado
            self.__estado = "cancelada"
            
            # Remover de reservas activas del servicio
            self.__servicio.remover_reserva_activa(self)
            
            # Política de cancelación: penalización del 10% si estaba confirmada
            if estado_anterior == "confirmada" and self.__costo_total > 0:
                penalizacion = self.__costo_total * 0.10
                self.__notas = f"Cancelada. Penalización: ${penalizacion:.2f}. Motivo: {motivo}"
            else:
                self.__notas = f"Cancelada. Motivo: {motivo}"
            
            return True
            
        except ReservaInvalidaException:
            raise
        except Exception as e:
            raise ReservaInvalidaException(f"Error al cancelar reserva: {e}") from e
    
    def iniciar_servicio(self) -> bool:
        """Inicia el servicio (transición a 'en_proceso')."""
        try:
            if self.__estado != "confirmada":
                raise ReservaInvalidaException(
                    f"No se puede iniciar una reserva en estado: {self.__estado}"
                )
            self.__estado = "en_proceso"
            return True
        except Exception as e:
            raise ReservaInvalidaException(f"Error al iniciar servicio: {e}") from e
    
    def completar_servicio(self) -> bool:
        """Completa el servicio (transición a 'completada')."""
        try:
            if self.__estado != "en_proceso":
                raise ReservaInvalidaException(
                    f"No se puede completar una reserva en estado: {self.__estado}"
                )
            self.__estado = "completada"
            self.__servicio.remover_reserva_activa(self)
            return True
        except Exception as e:
            raise ReservaInvalidaException(f"Error al completar servicio: {e}") from e
    
    def _calcular_costo(self):
        """Calcula el costo total según el tipo de servicio (polimorfismo).
        
        Cada tipo de servicio tiene su propia fórmula de cálculo.
        """
        try:
            if isinstance(self.__servicio, ServicioSala):
                num_personas = self.__parametros_adicionales.get('num_personas', 1)
                self.__costo_total = self.__servicio.calcular_costo_final(
                    self.__duracion_horas, 0.19, 0.0, num_personas
                )
            
            elif isinstance(self.__servicio, ServicioEquipo):
                seguro = self.__parametros_adicionales.get('seguro', False)
                self.__costo_total = self.__servicio.calcular_costo_final(
                    self.__duracion_horas, 0.19, 0.0, seguro
                )
            
            elif isinstance(self.__servicio, ServicioAsesoria):
                materiales = self.__parametros_adicionales.get('materiales', False)
                # Descuento según tipo de cliente
                descuento = 0.1 if self.__cliente.tipo_cliente == "premium" else 0.0
                descuento = 0.2 if self.__cliente.tipo_cliente == "empresarial" else descuento
                
                self.__costo_total = self.__servicio.calcular_costo_final(
                    self.__duracion_horas, 0.19, descuento, materiales
                )
            else:
                self.__costo_total = self.__servicio.calcular_costo_final(
                    self.__duracion_horas, 0.19, 0.0
                )
                
        except Exception as e:
            raise CalculoException(f"Error calculando costo de reserva: {e}") from e
    
    def validar(self) -> bool:
        """Valida los datos de la reserva."""
        return all([
            self.__cliente is not None,
            self.__servicio is not None,
            self.__duracion_horas > 0,
            self.__estado in self.ESTADOS
        ])
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte la reserva a diccionario."""
        return {
            "identificador": self.identificador,
            "cliente_id": self.__cliente.identificador,
            "cliente_nombre": self.__cliente.nombre,
            "servicio_id": self.__servicio.identificador,
            "servicio_nombre": self.__servicio.nombre,
            "duracion_horas": self.__duracion_horas,
            "fecha_inicio": self.__fecha_inicio,
            "estado": self.__estado,
            "costo_total": self.__costo_total,
            "notas": self.__notas,
            "parametros": self.__parametros_adicionales
        }
    
    def __str__(self) -> str:
        return (f"Reserva {self.identificador}: {self.__cliente.nombre} -> "
                f"{self.__servicio.nombre} [{self.__estado}] ${self.__costo_total:.2f}")


# ============================================================
# 7. CLASE SISTEMA (Controlador Principal)
# ============================================================

class SistemaSoftwareFJ:
    """Clase principal que controla todo el sistema Software FJ.
    
    Gestiona clientes, servicios y reservas en memoria (sin base de datos).
    Implementa el patrón Façade para simplificar la interfaz del sistema.
    
    Attributes:
        __clientes: Diccionario de clientes registrados
        __servicios: Diccionario de servicios disponibles
        __reservas: Diccionario de reservas creadas
        __logger: Instancia del sistema de logs
    """
    
    def __init__(self):
        self.__clientes: Dict[str, Cliente] = {}
        self.__servicios: Dict[str, Servicio] = {}
        self.__reservas: Dict[str, Reserva] = {}
        self.__logger = Logger()
        self.__contadores = {"clientes": 0, "servicios": 0, "reservas": 0}
        
        self.__logger.log_evento("Sistema Software FJ inicializado")
    
    @property
    def logger(self) -> Logger:
        """Obtiene el logger del sistema."""
        return self.__logger
    
    # === GESTIÓN DE CLIENTES ===
    
    def registrar_cliente(self, nombre: str, email: str, telefono: str, 
                        documento: str, tipo: str = "regular") -> Optional[Cliente]:
        """Registra un nuevo cliente con manejo de excepciones.
        
        Args:
            nombre: Nombre completo
            email: Correo electrónico
            telefono: Teléfono de contacto
            documento: Documento de identidad
            tipo: Tipo de cliente (regular, premium, empresarial)
        
        Returns:
            Cliente: El cliente creado, o None si hubo error
        """
        try:
            self.__contadores["clientes"] += 1
            identificador = f"CLI-{self.__contadores['clientes']:04d}"
            
            cliente = Cliente(identificador, nombre, email, telefono, documento, tipo)
            
            if identificador in self.__clientes:
                raise ClienteInvalidoException(f"Cliente {identificador} ya existe")
            
            self.__clientes[identificador] = cliente
            self.__logger.log_exito(f"Cliente registrado: {cliente}")
            return cliente
            
        except ClienteInvalidoException as e:
            self.__logger.log_error(e, "Registro de cliente")
            print(f" Error: {e}")
            return None
        except Exception as e:
            self.__logger.log_error(e, "Error inesperado en registro de cliente")
            print(f" Error inesperado: {e}")
            return None
    
    def buscar_cliente(self, identificador: str) -> Optional[Cliente]:
        """Busca un cliente por su identificador."""
        try:
            cliente = self.__clientes.get(identificador)
            if not cliente:
                raise ClienteInvalidoException(f"Cliente {identificador} no encontrado")
            return cliente
        except ClienteInvalidoException as e:
            self.__logger.log_error(e, "Búsqueda de cliente")
            return None
    
    def listar_clientes(self) -> List[Cliente]:
        """Lista todos los clientes activos."""
        return [c for c in self.__clientes.values() if c.activo]
    
    # === GESTIÓN DE SERVICIOS ===
    
    def registrar_servicio_sala(self, nombre: str, descripcion: str,
                                 costo_base: float, capacidad: int,
                                 equipamiento: List[str], ubicacion: str) -> Optional[ServicioSala]:
        """Registra un servicio de sala."""
        try:
            self.__contadores["servicios"] += 1
            identificador = f"SAL-{self.__contadores['servicios']:04d}"
            
            servicio = ServicioSala(identificador, nombre, descripcion, 
                                   costo_base, capacidad, equipamiento, ubicacion)
            
            self.__servicios[identificador] = servicio
            self.__logger.log_exito(f"Servicio de sala registrado: {servicio}")
            return servicio
            
        except Exception as e:
            self.__logger.log_error(e, "Registro de servicio sala")
            print(f" Error: {e}")
            return None
    
    def registrar_servicio_equipo(self, nombre: str, descripcion: str,
                                   costo_base: float, tipo_equipo: str,
                                   marca: str, modelo: str, estado: str = "nuevo") -> Optional[ServicioEquipo]:
        """Registra un servicio de alquiler de equipo."""
        try:
            self.__contadores["servicios"] += 1
            identificador = f"EQP-{self.__contadores['servicios']:04d}"
            
            servicio = ServicioEquipo(identificador, nombre, descripcion,
                                     costo_base, tipo_equipo, marca, modelo, estado)
            
            self.__servicios[identificador] = servicio
            self.__logger.log_exito(f"Servicio de equipo registrado: {servicio}")
            return servicio
            
        except Exception as e:
            self.__logger.log_error(e, "Registro de servicio equipo")
            print(f" Error: {e}")
            return None
    
    def registrar_servicio_asesoria(self, nombre: str, descripcion: str,
                                     costo_base: float, area: str,
                                     nivel: str = "senior", modalidad: str = "virtual") -> Optional[ServicioAsesoria]:
        """Registra un servicio de asesoría."""
        try:
            self.__contadores["servicios"] += 1
            identificador = f"ASE-{self.__contadores['servicios']:04d}"
            
            servicio = ServicioAsesoria(identificador, nombre, descripcion,
                                       costo_base, area, nivel, modalidad)
            
            self.__servicios[identificador] = servicio
            self.__logger.log_exito(f"Servicio de asesoría registrado: {servicio}")
            return servicio
            
        except Exception as e:
            self.__logger.log_error(e, "Registro de servicio asesoría")
            print(f" Error: {e}")
            return None
    
    def buscar_servicio(self, identificador: str) -> Optional[Servicio]:
        """Busca un servicio por identificador."""
        try:
            servicio = self.__servicios.get(identificador)
            if not servicio:
                raise ServicioNoDisponibleException(f"Servicio {identificador} no encontrado")
            return servicio
        except ServicioNoDisponibleException as e:
            self.__logger.log_error(e, "Búsqueda de servicio")
            return None
    
    def listar_servicios_disponibles(self) -> List[Servicio]:
        """Lista servicios disponibles."""
        return [s for s in self.__servicios.values() if s.disponible and s.activo]
    
    # === GESTIÓN DE RESERVAS ===
    
    def crear_reserva(self, cliente_id: str, servicio_id: str, 
                     duracion_horas: float, **parametros) -> Optional[Reserva]:
        """Crea y confirma una nueva reserva.
        
        Implementa manejo de excepciones con try/except/else/finally
        y encadenamiento de excepciones.
        
        Args:
            cliente_id: ID del cliente
            servicio_id: ID del servicio
            duracion_horas: Duración en horas
            **parametros: Parámetros adicionales según el servicio
        
        Returns:
            Reserva: La reserva creada, o None si hubo error
        """
        try:
            # Validar existencia de cliente y servicio
            cliente = self.buscar_cliente(cliente_id)
            if not cliente:
                raise ParametroFaltanteException("Cliente no encontrado")
            
            servicio = self.buscar_servicio(servicio_id)
            if not servicio:
                raise ParametroFaltanteException("Servicio no encontrado")
            
            # Crear reserva
            self.__contadores["reservas"] += 1
            identificador = f"RES-{self.__contadores['reservas']:04d}"
            
            reserva = Reserva(identificador, cliente, servicio, duracion_horas)
            
            # Agregar parámetros adicionales
            for clave, valor in parametros.items():
                reserva.agregar_parametro(clave, valor)
            
            # Confirmar reserva
            if reserva.confirmar():
                self.__reservas[identificador] = reserva
                self.__logger.log_exito(f"Reserva creada y confirmada: {reserva}")
                return reserva
            else:
                raise ReservaInvalidaException("No se pudo confirmar la reserva")
                
        except (ParametroFaltanteException, ReservaInvalidaException, 
                ServicioNoDisponibleException, ClienteInvalidoException) as e:
            self.__logger.log_error(e, "Creación de reserva")
            print(f" Error en reserva: {e}")
            return None
        except Exception as e:
            self.__logger.log_error(e, "Error inesperado en creación de reserva")
            print(f" Error inesperado: {e}")
            return None
    
    def cancelar_reserva(self, reserva_id: str, motivo: str = "") -> bool:
        """Cancela una reserva existente."""
        try:
            reserva = self.__reservas.get(reserva_id)
            if not reserva:
                raise ReservaInvalidaException(f"Reserva {reserva_id} no encontrada")
            
            if reserva.cancelar(motivo):
                self.__logger.log_exito(f"Reserva cancelada: {reserva_id}")
                return True
            return False
            
        except ReservaInvalidaException as e:
            self.__logger.log_error(e, "Cancelación de reserva")
            print(f" Error: {e}")
            return False
        except Exception as e:
            self.__logger.log_error(e, "Error inesperado en cancelación")
            return False
    
    def listar_reservas(self, estado: str = None) -> List[Reserva]:
        """Lista reservas, opcionalmente filtradas por estado."""
        reservas = list(self.__reservas.values())
        if estado:
            reservas = [r for r in reservas if r.estado == estado]
        return reservas
    
    # === REPORTES Y ESTADÍSTICAS ===
    
    def generar_reporte(self) -> str:
        """Genera un reporte general del sistema."""
        reporte = []
        reporte.append("=" * 60)
        reporte.append("REPORTE DEL SISTEMA SOFTWARE FJ")
        reporte.append("=" * 60)
        reporte.append(f"Total Clientes: {len(self.__clientes)}")
        reporte.append(f"Total Servicios: {len(self.__servicios)}")
        reporte.append(f"Total Reservas: {len(self.__reservas)}")
        reporte.append("")
        reporte.append("RESERVAS POR ESTADO:")
        for estado in Reserva.ESTADOS:
            cantidad = len([r for r in self.__reservas.values() if r.estado == estado])
            reporte.append(f"  {estado}: {cantidad}")
        reporte.append("")
        reporte.append("INGRESOS TOTALES: ${:.2f}".format(
            sum(r.costo_total for r in self.__reservas.values() if r.estado == "completada")
        ))
        reporte.append("=" * 60)
        
        return "\n".join(reporte)
    
    def exportar_datos_json(self, archivo: str = "datos_software_fj.json"):
        """Exporta todos los datos a JSON (simulación de persistencia)."""
        try:
            datos = {
                "clientes": [c.to_dict() for c in self.__clientes.values()],
                "servicios": [s.to_dict() for s in self.__servicios.values()],
                "reservas": [r.to_dict() for r in self.__reservas.values()]
            }
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            self.__logger.log_exito(f"Datos exportados a {archivo}")
            return True
        except Exception as e:
            self.__logger.log_error(e, "Exportación de datos")
            return False


# ============================================================
# 8. SIMULACIÓN DE OPERACIONES
# ============================================================

def ejecutar_simulacion():
    """Ejecuta la simulación completa del sistema con 10+ operaciones."""
    
    print("=" * 70)
    print("SIMULACIÓN DEL SISTEMA SOFTWARE FJ - FASE 4")
    print("Programación Orientada a Objetos - UNAD")
    print("=" * 70)
    
    # Inicializar sistema
    sistema = SistemaSoftwareFJ()
    
    print("\n FASE 1: REGISTRO DE CLIENTES")
    print("-" * 70)
    
    # Clientes válidos
    c1 = sistema.registrar_cliente("Juan Pérez", "juan.perez@email.com", 
                                    "3123456789", "12345678", "regular")
    c2 = sistema.registrar_cliente("María González", "maria.g@empresa.com", 
                                    "3009876543", "87654321", "premium")
    c3 = sistema.registrar_cliente("Empresa ABC S.A.S.", "contacto@abc.com", 
                                    "6012345678", "901234567", "empresarial")
    
    # Clientes inválidos
    sistema.registrar_cliente("Error Email", "emailinvalido", "3001112222", "11122233", "regular")
    sistema.registrar_cliente("Error Teléfono", "test@test.com", "300ABC123", "22233344", "regular")
    sistema.registrar_cliente("Error Tipo", "tipo@test.com", "3004445555", "33344455", "vip")
    
    print("\n FASE 2: CREACIÓN DE SERVICIOS")
    print("-" * 70)
    
    # Servicios válidos
    s1 = sistema.registrar_servicio_sala(
        "Sala Ejecutiva A", "Sala premium con vista panorámica",
        150000.0, 20, ["Proyector 4K", "Video conferencia", "WiFi"], 
        "Edificio Principal, Piso 15"
    )
    
    s2 = sistema.registrar_servicio_equipo(
        "Laptop Dell XPS 15", "Laptop alto rendimiento",
        80000.0, "Computadora portátil", "Dell", "XPS 15 9520", "nuevo"
    )
    
    s3 = sistema.registrar_servicio_asesoria(
        "Consultoría Software", "Diseño de sistemas escalables",
        250000.0, "Ingeniería de Software", "experto", "presencial"
    )
    
    print("\n FASE 3: RESERVAS EXITOSAS")
    print("-" * 70)
    
    # Reservas válidas
    if c1 and s1:
        r1 = sistema.crear_reserva(c1.identificador, s1.identificador, 
                                    4.0, num_personas=15)
        if r1:
            print(f" {r1} - Costo: ${r1.costo_total:,.2f}")
    
    if c2 and s2:
        r2 = sistema.crear_reserva(c2.identificador, s2.identificador, 
                                    72.0, seguro=True, dias=3)
        if r2:
            print(f" {r2} - Costo: ${r2.costo_total:,.2f}")
    
    if c3 and s3:
        r3 = sistema.crear_reserva(c3.identificador, s3.identificador, 
                                    2.0, materiales=True, tema="Microservicios")
        if r3:
            print(f" {r3} - Costo: ${r3.costo_total:,.2f}")
    
    if c2 and s1:
        r4 = sistema.crear_reserva(c2.identificador, s1.identificador, 
                                    8.0, num_personas=18)
        if r4:
            print(f" {r4} - Costo: ${r4.costo_total:,.2f}")
    
    print("\n FASE 4: RESERVAS FALLIDAS")
    print("-" * 70)
    
    # Reservas fallidas
    if s2:
        s2.disponible = False
        sistema.crear_reserva(c1.identificador if c1 else "", s2.identificador, 24.0)
        s2.disponible = True
    
    sistema.crear_reserva("CLI-9999", s1.identificador if s1 else "", 2.0, num_personas=5)
    
    if c1 and s1:
        sistema.crear_reserva(c1.identificador, s1.identificador, 2.0, num_personas=25)
    
    if c1 and s1:
        sistema.crear_reserva(c1.identificador, s1.identificador, -5.0, num_personas=5)
    
    print("\n FASE 5: CANCELACIONES Y TRANSICIONES")
    print("-" * 70)
    
    # Cancelar reserva
    if r1:
        sistema.cancelar_reserva(r1.identificador, "Cambio de fecha")
        print(f" Reserva {r1.identificador} cancelada")
    
    # Transiciones de estado
    if r3:
        r3.iniciar_servicio()
        print(f" Reserva {r3.identificador} en proceso")
        r3.completar_servicio()
        print(f" Reserva {r3.identificador} completada")
    
    print("\n" + "=" * 70)
    print(" REPORTE FINAL")
    print("=" * 70)
    print(sistema.generar_reporte())
    
    # Exportar datos
    sistema.exportar_datos_json("datos_software_fj.json")
    print("\n✅ Datos exportados a datos_software_fj.json")
    print("✅ Logs guardados en logs_software_fj.txt")


# ============================================================
# PUNTO DE ENTRADA
# ============================================================

if __name__ == "__main__":
    ejecutar_simulacion()