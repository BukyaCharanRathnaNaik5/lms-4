def is_trainer(user):
    """
    Returns True if the user is authenticated and belongs to the 'Trainers' group,
    or if they are a superuser.
    """
    if user.is_authenticated:
        return user.groups.filter(name='Trainers').exists() or user.is_superuser
    return False