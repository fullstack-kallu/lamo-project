from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):

    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('USER', 'User'),
        ('WORKER', 'Worker'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='USER'
    )

    def __str__(self):
        return self.username
    
class Service(models.Model):

    name = models.CharField( max_length=100, unique=True)
    description = models.TextField()
    image = models.ImageField(upload_to='services/', blank=True,  null=True )
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # icon = models.CharField( max_length=100, default='bi bi-tools')
    is_active = models.BooleanField( default=True)
    is_featured = models.BooleanField( default=False)
    # sort_order = models.PositiveIntegerField( default=0)
    created_at = models.DateTimeField( auto_now_add=True)
    updated_at = models.DateTimeField( auto_now=True )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

# ============================================================
# WORKER PROFILE
# ============================================================

class WorkerProfile(models.Model):

    AVAILABILITY_CHOICES = (
        ('Full Time', 'Full Time'),
        ('Part Time', 'Part Time'),
        ('Weekends', 'Weekends'),
        ('Flexible', 'Flexible'),
    )

    WORK_STATUS_CHOICES = (
        ('AVAILABLE', 'Available'),
        ('ON_DUTY', 'On Duty'),
        ('LEAVE', 'On Leave'),
    )

    DISTRICT_CHOICES = (
        ('Thiruvananthapuram', 'Thiruvananthapuram'),
        ('Kollam', 'Kollam'),
        ('Pathanamthitta', 'Pathanamthitta'),
        ('Alappuzha', 'Alappuzha'),
        ('Kottayam', 'Kottayam'),
        ('Idukki', 'Idukki'),
        ('Ernakulam', 'Ernakulam'),
        ('Thrissur', 'Thrissur'),
        ('Palakkad', 'Palakkad'),
        ('Malappuram', 'Malappuram'),
        ('Kozhikode', 'Kozhikode'),
        ('Wayanad', 'Wayanad'),
        ('Kannur', 'Kannur'),
        ('Kasaragod', 'Kasaragod'),
    )

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='worker_profile'
    )

    phone = models.CharField(max_length=15)

    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workers'
    )

    experience_years = models.PositiveIntegerField(default=0)

    district = models.CharField(
        max_length=50,
        choices=DISTRICT_CHOICES
    )

    availability = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES
    )

    work_status = models.CharField(
        max_length=20,
        choices=WORK_STATUS_CHOICES,
        default='AVAILABLE'
    )

    proof_document = models.FileField(
        upload_to='worker_proofs/'
    )

    address = models.TextField()

    profile_image = models.ImageField(
        upload_to='workers/',
        blank=True,
        null=True
    )

    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username
# ============================================================
# BOOKING
# ============================================================

class Booking(models.Model):

    STATUS_CHOICES = (
    ('PENDING', 'Pending'),
    ('ACCEPTED', 'Accepted'),
    ('IN_PROGRESS', 'In Progress'),
    ('COMPLETION_REQUESTED', 'Completion Requested'),
    ('REJECTED', 'Rejected'),
    ('COMPLETED', 'Completed'),
    ('CANCELLED', 'Cancelled'),
)
    BOOKING_TYPE_CHOICES = (
        ('One Time', 'One Time'),
        ('Recurring', 'Recurring'),
        ('Emergency', 'Emergency'),
    )

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    worker = models.ForeignKey(
        WorkerProfile,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    booking_type = models.CharField(
        max_length=20,
        choices=BOOKING_TYPE_CHOICES,
        default='One Time'
    )

    date = models.DateField()

    time = models.CharField(
        max_length=50
    )

    start_time = models.TimeField(
        null=True,
        blank=True
    )

    end_time = models.TimeField(
        null=True,
        blank=True
    )

    location = models.TextField()

    description = models.TextField(
        blank=True
    )

    phone = models.CharField(
        max_length=15
    )

    estimated_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    is_paid = models.BooleanField(
        default=False
    )

    payment_method = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    status = models.CharField(
    max_length=30,
    choices=STATUS_CHOICES,
    default='PENDING'
)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):

        return (
            f"Booking #{self.id} - "
            f"{self.service.name} - "
            f"{self.customer.username}"
        )


# ============================================================
# PAYMENT
# ============================================================

class Payment(models.Model):

    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    )

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    razorpay_order_id = models.CharField(
        max_length=100,
        unique=True
    )

    razorpay_payment_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    razorpay_signature = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    payment_method = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment #{self.id} - Order: {self.razorpay_order_id} - Status: {self.status}"


# ============================================================
# NOTIFICATION
# ============================================================

class Notification(models.Model):

    NOTIFICATION_TYPES = (
        ('BOOKING', 'Booking'),
        ('BOOKING_UPDATE', 'Booking Update'),
        ('SYSTEM', 'System'),
    )

    recipient = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES,
        default='SYSTEM'
    )

    message = models.TextField()

    is_read = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):

        return f"{self.recipient.username} - {self.message[:40]}"

class Complaint(models.Model):

    SEVERITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    )

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='complaints'
    )

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    subject = models.CharField(max_length=200)

    description = models.TextField()

    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='MEDIUM'
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('OPEN', 'Open'),
            ('UNDER_REVIEW', 'Under Review'),
            ('RESOLVED', 'Resolved'),
            ('REJECTED', 'Rejected'),
        ],
        default='OPEN'
    )

    admin_remark = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)


# ============================================================
# REVIEW
# ============================================================

class Review(models.Model):

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='review'
    )

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='reviews_given'
    )

    worker = models.ForeignKey(
        WorkerProfile,
        on_delete=models.CASCADE,
        related_name='reviews_received'
    )

    rating = models.PositiveIntegerField(
        choices=[
            (1, '1 Star'),
            (2, '2 Stars'),
            (3, '3 Stars'),
            (4, '4 Stars'),
            (5, '5 Stars'),
        ]
    )

    comment = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"Review - Booking #{self.booking.id} - "
            f"{self.rating} Stars"
        )