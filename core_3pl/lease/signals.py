import hashlib
import hmac
import json
import os

import requests
from cryptography.fernet import Fernet
from django.dispatch import Signal, receiver
from dotenv import load_dotenv
from inventory.models import Inventory as InventoryModel
from users.models import Tenant as TenantModel

from lease.core.domain.entity import Lease

load_dotenv()

cipher = Fernet(os.environ["SECRET_ENCRYPTION_KEY"])

lease_activated = Signal()


@receiver(lease_activated)
def send_books_to_storefront(sender, lease: Lease, **kwargs):
    lease_id = lease.id
    tenant: TenantModel | None = TenantModel.objects.filter(id=lease.tenant_id).first()
    if tenant is None:
        print(f"Tenant {lease.tenant_id} not found — skipping webhook.")
        return
    rows = InventoryModel.objects.filter(lease_id=lease_id)
    books = []
    for row in rows:
        books.append(
            {
                "id": str(row.id),
                "lease_id": str(lease_id),
                "title": row.title,
                "author": row.author,
                "description": row.description,
                "format_type": row.format_type,
                "length": str(row.length),
                "width": str(row.width),
                "thickness": str(row.thickness),
                "unit_weight": str(row.unit_weight),
                "quantity": row.quantity,
                "unit_volume": str(row.unit_volume),
                "total_volume": str(row.total_volume),
                "total_weight": str(row.total_weight),
                "created_at": row.created_at.isoformat(),
                "updated_at": row.updated_at.isoformat(),
            }
        )

    try:
        # decrypted_secret = cipher.decrypt(tenant.encrypted_secret.encode("utf-8"))

        books_json = json.dumps(books, sort_keys=True, separators=(",", ":"))

        # for now we will use the same static hmac secrect for making the tag in prod we will use different per tenent
        # tag = hmac.new(decrypted_secret, books_json.encode("utf-8"), hashlib.sha256).hexdigest()
        tag = hmac.new(
            os.environ["HMAC_SECRET"].encode("utf-8"),
            books_json.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        payload = {
            "books": books,
            "tag": tag,
        }
        # url = "https://" + tenant.base_url + "/inventory/posts"
        # for testing we use hard coded url
        url = os.environ["STOREFRONT_WEBHOOK_URL"]
        response = requests.post(url, json=payload, timeout=10)
        print("status code:", response.status_code)
        print("Response text:", response.text)
    except Exception as e:
        print(f"webhook failed for lease {lease_id}: {e}")
