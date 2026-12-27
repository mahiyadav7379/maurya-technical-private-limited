from django.db import migrations, models


def populate_college_defaults(apps, schema_editor):
    OfferLetterAchievement = apps.get_model('core', 'OfferLetterAchievement')
    for obj in OfferLetterAchievement.objects.all():
        updated = False
        if not obj.technology:
            obj.technology = 'Python Full Stack'
            updated = True
        if not obj.college_name:
            obj.college_name = 'AKTU / BTEUP Lucknow'
            updated = True
        if updated:
            obj.save(update_fields=['technology', 'college_name'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0024_seed_offer_letter_achievements'),
    ]

    operations = [
        migrations.RenameField(
            model_name='offerletterachievement',
            old_name='student_name',
            new_name='name',
        ),
        migrations.RenameField(
            model_name='offerletterachievement',
            old_name='course_taken',
            new_name='technology',
        ),
        migrations.AddField(
            model_name='offerletterachievement',
            name='college_name',
            field=models.CharField(
                blank=True,
                default='',
                help_text="Student's college or institute name",
                max_length=200,
                verbose_name='College Name',
            ),
        ),
        migrations.AlterField(
            model_name='offerletterachievement',
            name='name',
            field=models.CharField(
                help_text='Student full name',
                max_length=150,
                verbose_name='Name',
            ),
        ),
        migrations.AlterField(
            model_name='offerletterachievement',
            name='technology',
            field=models.CharField(
                default='Python Full Stack',
                help_text='e.g. Python Full Stack, Django, MERN Stack, CAD/CAM',
                max_length=150,
                verbose_name='Technology',
            ),
        ),
        migrations.AlterField(
            model_name='offerletterachievement',
            name='display_order',
            field=models.PositiveIntegerField(
                default=1,
                help_text='Lower number appears first in the slider',
            ),
        ),
        migrations.AlterField(
            model_name='offerletterachievement',
            name='photo',
            field=models.FileField(
                blank=True,
                help_text='Upload offer letter photo directly',
                null=True,
                upload_to='offer_letter_photos/',
            ),
        ),
        migrations.AlterField(
            model_name='offerletterachievement',
            name='show_on_home',
            field=models.BooleanField(
                default=True,
                help_text="Show in Home Page 'Offer Letter Achievements' slider",
            ),
        ),
        migrations.RunPython(populate_college_defaults, reverse_code=migrations.RunPython.noop),
        migrations.RemoveField(model_name='offerletterachievement', name='achievement_note'),
        migrations.RemoveField(model_name='offerletterachievement', name='badge_text'),
        migrations.RemoveField(model_name='offerletterachievement', name='company_name'),
        migrations.RemoveField(model_name='offerletterachievement', name='designation'),
        migrations.RemoveField(model_name='offerletterachievement', name='offer_date'),
        migrations.RemoveField(model_name='offerletterachievement', name='offer_letter_file'),
        migrations.RemoveField(model_name='offerletterachievement', name='organization'),
        migrations.RemoveField(model_name='offerletterachievement', name='package'),
    ]
