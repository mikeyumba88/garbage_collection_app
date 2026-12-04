from django.db import models
from django.contrib.auth.models import User


class PickupRequest(models.Model):
    WASTE_TYPES = [
        ('household', 'Household waste'),
        ('recyclable', 'Recyclable'),
        ('organic', 'Organic / garden waste'),
        ('hazardous', 'Hazardous'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('completed', 'Completed'),
        ('missed', 'Missed'),
    ]

    resident = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='pickup_requests'
    )
    collector = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_pickups'
    )
    address = models.CharField(max_length=255)
    waste_type = models.CharField(max_length=20, choices=WASTE_TYPES)
    preferred_date = models.DateField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.resident.username} - {self.waste_type} ({self.status})"

#models
