import base64
from typing import List, Union

import requests

from src.shared.models.sendgrid_attachment_model import AttachmentModel


class ResendService:
    def __init__(self, resend_key: str, from_email: str, from_name: str = None):
        self._resend_key = resend_key
        self._from_email = from_email
        self._from_name = from_name or "Connecting Food"

    def send_email(self, to_emails: Union[list, str], subject: str, html_content: str, attachments: List[AttachmentModel]) -> tuple:
        if not self._resend_key:
            raise Exception("RESEND_API_KEY nao configurada.")
        if not self._from_email:
            raise Exception("MAIL_FROM nao configurado.")

        to_list = to_emails if isinstance(to_emails, list) else [to_emails]
        payload = {
            "from": f"{self._from_name} <{self._from_email}>",
            "to": to_list,
            "cc": [self._from_email],
            "subject": subject,
            "html": html_content,
        }

        if attachments:
            payload["attachments"] = [self.get_attachment(attachment) for attachment in attachments]

        try:
            response = requests.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {self._resend_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            body_txt = response.text
            if not response.ok:
                print(body_txt)
                raise Exception(f"Erro ao enviar email de:{self._from_email}, para: {to_emails}, assunto: {subject}")
            message_id = None
            try:
                message_id = response.json().get("id")
            except Exception:
                message_id = None
            return response.status_code, body_txt, message_id
        except Exception as e:
            err_message = f"Erro ao enviar email de:{self._from_email}, para: {to_emails}, assunto: {subject}"
            print(e)
            raise Exception(err_message)

    def get_attachment(self, attachment_model: AttachmentModel) -> dict:
        with open(attachment_model.file_path, 'rb') as f:
            data = f.read()
            f.close()
        encoded_file = base64.b64encode(data).decode()

        return {
            "filename": attachment_model.file_name,
            "content": encoded_file,
            "content_type": attachment_model.file_type,
        }
