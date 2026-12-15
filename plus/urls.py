"""URLs for the plus app — v2 gap-closing features."""
from django.urls import path

from . import views

app_name = "plus"

urlpatterns = [
    path("", views.index, name="index"),
    # Module 01 — auth
    path("password-reset/", views.password_reset_request, name="password_reset_request"),
    path("password-reset/confirm/", views.password_reset_confirm, name="password_reset_confirm"),
    path("2fa/", views.two_factor_setup, name="two_factor_setup"),
    path("identity-verification/", views.identity_verification, name="identity_verification"),
    path("social/<str:provider>/", views.social_login, name="social_login"),

    # Module 04 / 09 — profile & privacy
    path("profile/preview/", views.profile_preview, name="profile_preview"),
    path("profile/edit-history/", views.edit_history, name="edit_history"),
    path("album/", views.private_album, name="private_album"),
    path("sharing/", views.selective_sharing, name="selective_sharing"),
    path("block-contacts/", views.block_contacts, name="block_contacts"),

    # Module 06 / 07 — discovery & matching
    path("discover/", views.discovery_filtered, name="discovery_filtered"),
    path("match-history/", views.match_history, name="match_history"),

    # Module 08 — messaging
    path("chat/<int:match_id>/image/", views.send_image, name="send_image"),
    path("chat/<int:match_id>/voice/", views.send_voice, name="send_voice"),
    path("chat/<int:match_id>/gif/", views.send_gif, name="send_gif"),
    path("chat/message/<int:message_id>/react/", views.react_message, name="react_message"),
    path("chat/message/<int:message_id>/delete/", views.delete_message, name="delete_message"),
    path("chat/<int:match_id>/archive/", views.archive_conversation, name="archive_conversation"),
    path("chat/<int:match_id>/report/", views.report_from_chat, name="report_from_chat"),
    path("calls/", views.call_history, name="call_history"),

    # Module 10 — safety
    path("trusted-contacts/", views.trusted_contacts, name="trusted_contacts"),
    path("safety-checkins/", views.safety_checkins, name="safety_checkins"),

    # Module 11 — billing
    path("coupons/", views.coupons, name="coupons"),
    path("subscribe/annual/<str:tier>/", views.subscribe_annual, name="subscribe_annual"),
    path("refund/", views.refund_request_view, name="refund_request"),
    path("refunds/", views.refund_list, name="refund_list"),
    path("invoice/<int:txn_id>/", views.invoice_view, name="invoice"),

    # Module 13 — AI
    path("profile-assistant/", views.profile_assistant_view, name="profile_assistant"),
    path("icebreakers/<int:user_id>/", views.icebreakers, name="icebreakers"),
    path("support-assistant/", views.support_assistant_view, name="support_assistant"),

    # Module 15 — admin
    path("analytics/", views.analytics, name="analytics"),
    path("cms/", views.cms, name="cms"),
    path("promotions/", views.promotions, name="promotions"),
    path("reported-profiles/", views.reported_profiles, name="reported_profiles"),
    path("discovery-config/", views.discovery_config, name="discovery_config"),
    path("support-tickets/", views.support_tickets_admin, name="support_tickets_admin"),
    path("compliance/", views.compliance, name="compliance"),

    # Module 17 — i18n
    path("i18n/", views.i18n_settings, name="i18n_settings"),
]
