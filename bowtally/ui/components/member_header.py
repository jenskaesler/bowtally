# -*- coding: utf-8 -*-
"""Profilkopf im Mitglieder-Dialog: Avatar, Name, Mitgliedsnummer · Ort, Status-Chips."""
from bowtally.ui.components.profile_header import ProfileHeaderCard
from bowtally.ui.components.status_chip import MEMBER_PAYMENT_KINDS, membership_chip

MAX_FUNCTION_CHIPS = 3


class MemberHeaderCard(ProfileHeaderCard):
    def set_member(self, first_name: str, last_name: str, member_number: str, city: str,
                   membership_status: str, membership_type: str, is_helper: bool,
                   active_functions: list[str], member_since=None,
                   payment_status: str = "", helper_hours: dict | None = None) -> None:
        name = f"{first_name or ''} {last_name or ''}".strip() or "Neues Mitglied"
        sub = " · ".join(filter(None, [
            f"Mitgliedsnummer {member_number}" if member_number else "", city or "",
            f"Mitglied seit {member_since.strftime('%d.%m.%Y')}" if hasattr(member_since, 'strftime')
            else f"Mitglied seit {member_since.toString('dd.MM.yyyy')}" if member_since else ""]))
        chips = [membership_chip(membership_status)]
        if membership_type:
            chips.append((membership_type, "primary"))
        if payment_status:
            chips.append((f"Beitrag {payment_status}",
                          MEMBER_PAYMENT_KINDS.get(payment_status, "neutral")))
        if is_helper:
            chips.append(("Turnierhelfer", "neutral"))
        shown = active_functions[:MAX_FUNCTION_CHIPS]
        chips += [(f, "neutral") for f in shown]
        if len(active_functions) > len(shown):
            chips.append((f"+{len(active_functions) - len(shown)}", "muted"))
        self.set_profile(name, sub, chips)
        # helper hours of this and the last year, for helpers and anyone with hours so far
        hours = helper_hours or {}
        self.set_stats([(f"Helferstunden {year}", f"{value:.1f}".replace(".", ",") + " Std.")
                        for year, value in hours.items()]
                       if is_helper or any(hours.values()) else [])
