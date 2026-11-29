from capacity.core.domain.ports import Capacity as CapacityPort
from capacity.models import Capacity as CapacityModel

from .mappers import to_entity

class CapacityRepository(CapacityPort):

    def get(self):
        row = CapacityModel.objects.first()
        if row is None:
            return None
        return to_entity(row)

    def get_for_update(self):
        row = CapacityModel.objects.select_for_update().first()
        if row is None:
            return None
        return to_entity(row)

    def save(self, capacity):
        CapacityModel.objects.filter(id=capacity.id).update(
            total_capacity=capacity.total_capacity,
            current_allocated_space=capacity.current_allocated_space,
        )
