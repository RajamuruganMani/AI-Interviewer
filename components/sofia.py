from html import escape


AVATAR = """
<svg viewBox="0 0 96 96" role="img" aria-label="Sofia">
  <defs>
    <linearGradient id="sofia-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#EFF6FF"/>
      <stop offset="1" stop-color="#BFDBFE"/>
    </linearGradient>
    <linearGradient id="sofia-skin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#F3C8A8"/>
      <stop offset="1" stop-color="#D99A78"/>
    </linearGradient>
    <linearGradient id="sofia-hair" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#4B3734"/>
      <stop offset="1" stop-color="#211B20"/>
    </linearGradient>
    <linearGradient id="sofia-jacket" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#3869A8"/>
      <stop offset="1" stop-color="#193B6A"/>
    </linearGradient>
  </defs>
  <circle cx="48" cy="48" r="48" fill="url(#sofia-bg)"/>
  <path d="M10 96c2-19 15-30 38-30s36 11 38 30" fill="url(#sofia-jacket)"/>
  <path d="m37 68 11 12 11-12-5-8H42z" fill="#F8FAFC"/>
  <path d="M38 55h20v17c-5 8-15 8-20 0z" fill="url(#sofia-skin)"/>
  <path d="M25 43c-4-19 5-33 21-35 17-2 27 11 25 32l-3 21-9-7-24 1-8 8z" fill="url(#sofia-hair)"/>
  <ellipse cx="48" cy="42" rx="19" ry="24" fill="url(#sofia-skin)"/>
  <path d="M29 38c1-19 11-27 25-25 10 1 16 8 18 18-10-1-17-6-21-13-5 8-12 13-22 15z" fill="url(#sofia-hair)"/>
  <path d="M30 36c-5 4-5 15 1 19l2-13zM66 36c5 4 5 15-1 19l-2-13z" fill="#D99A78"/>
  <path d="M37 40c2-2 5-2 7 0m8 0c2-2 5-2 7 0" fill="none" stroke="#553B36" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M38 45h1m18 0h1" stroke="#302628" stroke-width="2.5" stroke-linecap="round"/>
  <path d="m48 46-2 7h4" fill="none" stroke="#C17E66" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M43 57c3 3 7 3 10 0" fill="none" stroke="#A95758" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M31 31c-1 10-1 23 4 29m29-29c1 10 1 23-4 29" fill="none" stroke="#75504A" stroke-width="1.2" opacity=".6"/>
  <circle cx="29" cy="54" r="2" fill="#D8B66A"/>
  <circle cx="67" cy="54" r="2" fill="#D8B66A"/>
</svg>
"""


def message(text: str, show_typing: bool = False) -> str:
    question = (
        '<div class="conversation-row sofia question-row">'
        f'<div class="conversation-avatar">{AVATAR}</div>'
        f'<div class="conversation-bubble"><span class="message-speaker">Sofia</span>'
        f"<p>{escape(text)}</p></div></div>"
    )
    if not show_typing:
        return question

    return (
        '<div class="sofia-prompt">'
        f"{typing_indicator()}"
        f"{question}</div>"
    )


def typing_indicator() -> str:
    return (
        '<div class="conversation-row sofia typing-row">'
        f'<div class="conversation-avatar">{AVATAR}</div>'
        '<div class="conversation-bubble typing-bubble"><strong>Sofia is typing...</strong>'
        '<span class="typing-dots" aria-hidden="true"><span></span><span></span><span></span></span>'
        "</div></div>"
    )


def candidate_message(text: str) -> str:
    return (
        '<div class="conversation-row candidate">'
        f'<div class="candidate-bubble"><strong>You</strong><br>{escape(text)}</div></div>'
    )
