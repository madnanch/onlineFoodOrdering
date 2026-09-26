import os
import shutil
from django.core.management.base import BaseCommand
from django.conf import settings

class Command(BaseCommand):
    help = 'Restores the SQLite database from a specified backup file'

    def add_arguments(self, parser):
        parser.add_argument('backup_filename', type=str, help='The filename of the backup in the backups/ directory')

    def handle(self, *args, **kwargs):
        backup_filename = kwargs['backup_filename']
        db_path = settings.DATABASES['default']['NAME']
        
        # Only restore if using SQLite
        if not str(db_path).endswith('.sqlite3'):
            self.stdout.write(self.style.ERROR('This restore script only supports SQLite databases.'))
            return
            
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        backup_path = os.path.join(backup_dir, backup_filename)
        
        if not os.path.exists(backup_path):
            self.stdout.write(self.style.ERROR(f'Backup file not found at {backup_path}'))
            return
            
        try:
            shutil.copy2(backup_path, db_path)
            self.stdout.write(self.style.SUCCESS(f'Successfully restored database from {backup_path}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to restore database: {str(e)}'))
