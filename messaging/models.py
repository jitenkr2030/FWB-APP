"""
Messaging app — Module 08 (Private Messaging & Communication).

Safety rules:
  * Messaging is only available after a mutual match.
  * Calls are only enabled after mutual match AND explicit call acceptance.
  * No unsolicited messaging to unmatched users in the initial version.
  * No harassment, coercion, non-consensual imagery, impersonation or scams.
"""
from django.db import models


class Conversation(models.Model):
    """A private chat bound to a mutual match (Module 08)."""
    match = models.OneToOneField(
        "discovery.Match", on_delete=models.CASCADE, related_name="conversation")
    created_at = models.DateTimeField(auto_now_add=True)
    is_muted_by_a = models.BooleanField(default=False)
    is_muted_by_b = models.BooleanField(default=False)
    is_archived_by_a = models.BooleanField(default=False)
    is_archived_by_b = models.BooleanField(default=False)

    def participants(self):
        return [self.match.user_a, self.match.user_b]

    def other_participant(self, user):
        return self.match.other_user(user)


class Message(models.Model):
    """A real-time message: text, image, voice, or GIF (Module 08)."""
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="sent_messages")
    body = models.TextField(blank=True)
    image = models.ImageField(upload_to="chat_images/", null=True, blank=True)
    voice = models.FileField(upload_to="chat_voice/", null=True, blank=True)
    gif_url = models.URLField(blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    flagged_spam = models.BooleanField(default=False)
    flagged_link = models.BooleanField(default=False)

    class Meta:
        ordering = ["sent_at"]

    @property
    def is_deleted(self):
        return self.deleted_at is not None


class MessageReaction(models.Model):
    """Emoji reactions on a message (Module 08)."""
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    emoji = models.CharField(max_length=8)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("message", "user")


class CallInvitation(models.Model):
    """Permission-based call invitation (Module 08).

    Calls are only enabled after a mutual match and explicit acceptance of the
    call invitation. Either participant can reject or block.
    """
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="call_invitations")
    caller = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="calls_initiated")
    callee = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="calls_received")
    kind = models.CharField(max_length=8, choices=[("audio", "Audio"), ("video", "Video")])
    status = models.CharField(max_length=12, choices=[
        ("pending", "Pending"), ("accepted", "Accepted"),
        ("rejected", "Rejected"), ("ended", "Ended"), ("blocked", "Blocked"),
    ], default="pending")
    invited_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-invited_at"]


class CallRecord(models.Model):
    """Optional call history (Module 08)."""
    invitation = models.OneToOneField(
        CallInvitation, on_delete=models.CASCADE, related_name="record")
    duration_seconds = models.PositiveIntegerField(default=0)
    notes = models.CharField(max_length=120, blank=True)
