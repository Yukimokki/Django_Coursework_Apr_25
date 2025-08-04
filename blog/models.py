from django.db import models

NULLABLE = {"blank": True, "null": True}


class Blog(models.Model):
    title = models.CharField(max_length=150, verbose_name="Headline")
    body = models.TextField(verbose_name="Text")
    preview_image = models.ImageField(upload_to="blog/preview", verbose_name="photo preview", **NULLABLE)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Creation data")
    is_published = models.BooleanField(default=False, verbose_name="published")
    slug = models.SlugField(max_length=150, verbose_name="Slug", **NULLABLE)
    views_count = models.PositiveIntegerField(default=0, verbose_name="number of views")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Blog"
        verbose_name_plural = "Blogs"
