from typing import Union, Dict, List

from src.config.db import DBConnection
from src.config.glpi_db import GLPIDBConnection


class BaseRepository:
    def __init__(self, connection: Union[DBConnection, GLPIDBConnection]):
        self.session = connection.get_session()
        self.cursor = connection.get_cursor()
        self.connection = connection

    def _execute_query(self, query: str, commit=False, args=[]) -> None:
        if len(args):
            self.cursor.execute(query, tuple(args))
        else:
            self.cursor.execute(query)
        
        if commit:
            self.session.commit()

    def get_arg_string(self, arg_len: int) -> str:
        return ",".join(["%s" for _ in range(arg_len)])

    def execute(self, query: str, commit=False, args=[]) -> None:
        try:
            self._execute_query(query, commit, args)
        except Exception as e:
            raise Exception(f"Erro ao executar query: {query} | no servidor: {self.connection.server}")

    def fetch(self, first=False) -> Union[Dict, List]:
        try:
            return self.cursor.fetchone() if first else self.cursor.fetchall()
        except Exception as e:
            raise Exception(f"Erro executar fetch de dados no servidor: {self.connection.server}")