### About

A photo library drive to share with our friends so far away!

### Running

The app only runs when a drive is mounted at `SSD_MOUNT` (default `/mnt/ssd`). It refuses to start otherwise, so photos never land on the SD card. The library (database and photos) is created in `library/` on that drive.

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
export SSD_MOUNT=/mnt/ssd SECRET_KEY=change-me
.venv/bin/python manage.py add-user Sebastian Gonzalez --admin
.venv/bin/flask run --port 8000
```

`add-user` prints the generated password. RAW previews need `exiftool` (`apt install libimage-exiftool-perl` on the Pi).

To test on a Mac, plug in any USB drive and use `SSD_MOUNT=/Volumes/YourDrive`. Avoid port 5000, macOS AirPlay uses it.

### Admin commands

```
manage.py add-user FIRST LAST [--admin]
manage.py reset-password USERNAME
manage.py disable-user USERNAME
manage.py enable-user USERNAME
manage.py list-users
manage.py set-avatar USERNAME PICTURE
manage.py remove-avatar USERNAME
```
