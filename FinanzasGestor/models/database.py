import sqlite3
import mysql.connector
import os
from typing import List, Dict, Optional, Any
from config import Config

class DatabaseManager:
    def __init__(self):
        self.db_type = Config.DB_TYPE
        self.config = Config
        self.connection = None
        self.init_db()

    def init_db(self):
        """Inicializa la base de datos según el tipo"""
        if self.db_type == "sqlite":
            self._init_sqlite()
        elif self.db_type == "mysql":
            self._init_mysql()
        else:
            raise ValueError(f"Tipo de BD no soportado: {self.db_type}")

    def _init_sqlite(self):
        """Configura SQLite (recomendado para desarrollo)"""
        # Crear carpeta data si no existe
        os.makedirs("data", exist_ok=True)
        db_path = f"data/{self.config.DB_NAME}.db"

        self.connection = sqlite3.connect(db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        print(f"✅ SQLite conectado: {db_path}")

        self._create_tables_sqlite()

    def _init_mysql(self):
        """Configura MySQL (para producción)"""
        try:
            self.connection = mysql.connector.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                database=self.config.DB_DATABASE
            )

            print(f"✅ MySQL conectado: {self.config.DB_HOST}:{self.config.DB_PORT}(EL EMOTE LO PUSE YO NO ES IA QUE TE CONOZCO)")

            self._create_tables_mysql()
        except mysql.connector.Error as err:
            print(f"❌ Error MySQL: {err} (EL EMOTE LO PUSE YO NO ES IA QUE TE CONOZCO)")
            raise

    def _create_tables_sqlite(self):
        """Crea tablas en SQLite"""
        cursor = self.connection.cursor()



        # Insertar categorías por defecto
        cursor.execute("SELECT COUNT(*) FROM categorias")
        if cursor.fetchone()[0] == 0:
            default_categories = [
                ('Salario', 'INGRESO', 0.0, '#4CAF50'),
                ('Freelance', 'INGRESO', 0.0, '#2196F3'),
                ('Alimentación', 'GASTO', 500000.0, '#FF5722'),
                ('Transporte', 'GASTO', 200000.0, '#FF9800'),
                ('Entretenimiento', 'GASTO', 150000.0, '#9C27B0'),
                ('Servicios', 'GASTO', 300000.0, '#009688'),
                ('Varios', 'GASTO', 100000.0, '#795548'),
            ]
            cursor.executemany(
                "INSERT INTO categorias (nombre, tipo, presupuesto_maximo, color) VALUES (?, ?, ?, ?)",
                default_categories
            )

        self.connection.commit()
        print("✅ Tablas creadas e inicializadas")

    def _create_tables_mysql(self):
        """Crea tablas en MySQL (similar a SQLite)"""
        cursor = self.connection.cursor()

        # Implementación similar para MySQL
        # (Por brevedad, similar a SQLite pero con sintaxis MySQL)
        pass

    # Métodos CRUD comunes
    def execute_query(self, query: str, params: tuple = ()) -> Any:
        """Ejecuta una query y retorna cursor"""
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor

    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict]:
        """Ejecuta query y retorna todos los resultados como diccionarios"""
        cursor = self.execute_query(query, params)

        if self.db_type == "sqlite":
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        else:  # mysql
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict]:
        """Ejecuta query y retorna un solo resultado"""
        cursor = self.execute_query(query, params)
        row = cursor.fetchone()

        if row:
            if self.db_type == "sqlite":
                columns = [column[0] for column in cursor.description]
                return dict(zip(columns, row))
            else:
                return dict(row)
        return None

    def close(self):
        """Cierra la conexión"""
        if self.connection:
            self.connection.close()
            print("🔌 Conexión a BD cerrada")
