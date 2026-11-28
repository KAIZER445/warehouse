from capacity.core.domain.enums import Operators
from capacity.core.domain.ports_service import CapacityServicePort
from django.db import transaction
from lease.core.domain.dto import QuoteResult
from lease.core.domain.entity import Lease
from lease.core.domain.ports import Lease as LeasePort
from lease.core.domain.ports_service import LeaseServicePort
from lease.signals import lease_activated


class LeaseService(LeaseServicePort):
    def __init__(
        self,
        repo: LeasePort,
        capacity_service: CapacityServicePort | None = None,
    ):
        self.repo = repo
        if capacity_service is None:
            from capacity.adapters.driven.repositories import CapacityRepository
            from capacity.core.application.services import CapacityService

            self.capacity_service: CapacityServicePort = CapacityService(
                CapacityRepository()
            )
        else:
            self.capacity_service = capacity_service

    def create_quote(self, tenant_id, books):
        lease = Lease.create_quote(tenant_id=tenant_id, books = books)
        lease_id = self.repo.save(lease=lease, books=books)
        return QuoteResult(
            lease_id = lease_id,
            status=lease.status,
            minimum_required_space = lease.minimum_required_space,
            box_combination = lease.box_combination
        )

    @transaction.atomic
    def activate_lease(self, lease_id, tenant_id, selected_space, term_months, start_date):
        lease: Lease | None = self.repo.get_by_id_and_tenant(tenant_id=tenant_id, lease_id=lease_id)
        if lease is None:
            raise LookupError("failed to find lease")

        lease.activate_lease(
            selected_space=selected_space,
            term_months = term_months,
            start_date = start_date
        )

        self.capacity_service.update_allocated_space(
            amount=selected_space,
            operation=Operators.ADDITION,
        )

        self.repo.activate(lease=lease)
        
        transaction.on_commit(
            lambda: lease_activated.send(
                sender = self.__class__, lease = lease
            )
        )
        return lease
