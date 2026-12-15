"""Shared attack geometry for local combat and host-resolved co-op swings."""
import pygame


def attack_area(body, facing_right, reach=None):
    """Cover the player's body as well as the usual forward attack reach."""
    body = pygame.Rect(body)
    reach = body.width if reach is None else max(0, int(reach))
    return pygame.Rect(body.left if facing_right else body.left - reach,
                       body.top, body.width + reach, body.height)
