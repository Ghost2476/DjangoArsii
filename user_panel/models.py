from django.db import models

class Member(models.Model):
    STATUS_CHOICES = [('active','Active'),('guest','Guest'),('inactive','Inactive')]
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    role       = models.CharField(max_length=100, blank=True)
    email      = models.EmailField(blank=True)
    department = models.CharField(max_length=100, blank=True)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    def __str__(self): return f"{self.first_name} {self.last_name}"

class Event(models.Model):
    TYPE_CHOICES   = [('event','Event'),('training','Training'),('competition','Competition'),('other','Other')]
    STATUS_CHOICES = [('planned','Planned'),('in_progress','In Progress'),('completed','Completed'),('to_confirm','To Confirm')]
    title       = models.CharField(max_length=200)
    date        = models.DateField()
    budget      = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    type        = models.CharField(max_length=20, choices=TYPE_CHOICES, default='event')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    description = models.TextField(blank=True)
    def __str__(self): return self.title

class Collaboration(models.Model):
    TYPE_CHOICES = [('competition','Competition'),('training','Training'),('event','Event'),('workshop','Workshop')]
    event        = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='collaborations')
    partner_club = models.CharField(max_length=200)
    type         = models.CharField(max_length=20, choices=TYPE_CHOICES, default='event')
    date         = models.DateField()
    def __str__(self): return f"{self.partner_club} — {self.event.title}"

def media_upload_path(instance, filename):
    return f'media_files/{instance.type}/{filename}'

class MediaFile(models.Model):
    TYPE_CHOICES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('document', 'Document'),
    ]
    filename  = models.CharField(max_length=255, blank=True)
    file      = models.FileField(upload_to=media_upload_path, null=True, blank=True)
    type      = models.CharField(max_length=20, choices=TYPE_CHOICES)
    date      = models.DateField()
    event     = models.ForeignKey('Event', on_delete=models.SET_NULL, null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.file and not self.filename:
            self.filename = self.file.name.split('/')[-1]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.filename