# Frontend Refresh Design

## Overview

This design refreshes the existing web frontend for the RAG Q&A system. The goal is to preserve the current backend capabilities and retrieval workflow while replacing the current minimal interface with a more intentional chat-oriented workspace.

The visual reference point is modern conversational tooling, but the result should not imitate ChatGPT directly. The interface should borrow the clarity of a chat workspace while establishing its own tone: restrained, readable, and slightly literary.

## Goals

- Keep the current product structure centered on chat and evidence-backed answers.
- Improve information hierarchy, readability, and perceived quality.
- Make the interface feel like a focused long-text research assistant rather than a demo page.
- Preserve support for both sample knowledge-base ingestion and local document ingestion.
- Improve how citations and answer evidence are displayed.

## Non-Goals

- No backend architecture changes beyond what is needed to support the existing UI contract.
- No account system, session persistence, or multi-user UX.
- No direct cloning of ChatGPT styling, spacing, or interaction language.
- No framework migration; the frontend remains static HTML/CSS/JS.

## Product Positioning

The refreshed frontend should sit between two modes:

- A knowledge tool interface
- A literary reading assistant

The chosen direction is a balanced hybrid:

- Core structure remains tool-like and efficient
- Typography, color, and evidence presentation add a subtle literary tone

This is especially appropriate for RAG over works like *Dream of the Red Chamber*, where the product should feel better suited to close reading than a generic admin dashboard.

## Layout

## High-Level Structure

The page uses a two-column workspace on desktop and a stacked layout on mobile.

### Desktop

- Narrow top header band
- Left sidebar for knowledge-base status and actions
- Right main panel for conversation and evidence

### Mobile

- Header remains at top
- Sidebar collapses into a compact status card
- Chat area becomes primary
- Citation details move below the current answer rather than occupying a persistent side area

## Header

The top header is not a traditional app navigation bar. It acts as a compact context band that shows:

- Product title
- Short descriptor
- Current knowledge-base mode or status

It should be visually quiet and avoid large navigation chrome.

## Sidebar

The left sidebar contains operational context rather than navigation.

### Sidebar sections

- Knowledge-base summary card
- Ingestion action area
- Data source explanation
- System guidance note

### Sidebar content

- Indexed file count
- Chunk count
- Active source mode
- Button to rebuild sample knowledge base
- Button to rebuild local document knowledge base
- Short note that answers are grounded in indexed text only

The sidebar should read like a compact control surface, not a settings panel.

## Main Conversation Area

The right side is the primary reading and interaction surface.

It includes:

- Scrollable conversation history
- Answer-aligned evidence previews
- Sticky bottom input composer

The conversation area should feel spacious enough for long Chinese text without becoming visually loose.

## Visual Direction

## Design Principles

- Quiet and deliberate rather than flashy
- More editorial than dashboard-like
- Soft contrast instead of stark monochrome
- Minimal ornament, but not sterile

## Color System

The interface should avoid pure white, purple accents, and high-contrast chatbot clichés.

### Core palette

- Background: warm paper-toned neutral
- Surface: soft off-white
- Primary text: deep ink gray
- Accent: muted blue-green or desaturated teal
- Secondary accent: restrained copper or brown-gold
- Borders: subtle warm gray

The palette should support long reading sessions and feel credible for literary material.

## Typography

Typography should reinforce the reading-assistant identity.

### Recommended treatment

- Headings: serif or humanist family with more character
- Body/UI text: clean sans-serif for clarity
- Answer content: slightly larger line height for comfortable reading
- Citation text: smaller, denser, clearly separated from answers

Typography should distinguish:

- Product framing
- User queries
- Assistant answers
- Source evidence

## Motion

Motion should be sparse and purposeful.

Use:

- Subtle entrance fade and lift on first load
- Gentle reveal for new assistant answers
- Smooth expansion for citation details

Avoid:

- Excessive hover animation
- Bouncy micro-interactions
- Decorative motion unrelated to reading flow

## Conversation UX

## Message Structure

### User messages

- Right-aligned
- Compact
- Visually secondary to answer content
- Styled as understated prompts, not oversized bubbles

### Assistant messages

- Left-aligned
- Wider and more document-like
- Presented more like readable response blocks than messaging bubbles

The assistant area should prioritize paragraph readability over “chat bubble” familiarity.

## Answer and Evidence Relationship

The current design separates answer and sources too aggressively. The refresh should bind them together more clearly.

### New evidence model

- Each assistant answer includes a small evidence row beneath it
- Show 1 to 2 top citations inline by default
- Provide a “view all sources” interaction for expanded evidence
- Keep evidence context attached to the relevant answer

This makes the product feel like a retrieval assistant rather than a generic chatbot with an afterthought source list.

## Citation Cards

Each citation card should include:

- Source filename or chapter title
- Short excerpt
- Visual separation from answer text
- Optional keyword emphasis if easy to implement cleanly

Citation cards should feel like reading references, not alert boxes.

## Empty and Low-Evidence States

The interface should explicitly handle the following states:

- No knowledge base built yet
- Rebuild in progress
- Answer returned with no adequate evidence
- Network or server failure

These states should use calm, informative language instead of error-heavy styling.

## Input Composer

The composer remains fixed at the bottom of the conversation panel.

### Composer behavior

- Multi-line text input
- Clear send action
- Preserve enough height for longer questions
- Surface current system state nearby when useful

### Composer context

Above or near the composer, show lightweight context such as:

- Knowledge base ready
- Indexed file count
- Last build result

This helps users understand whether the system is ready to answer grounded questions.

## Responsive Behavior

The refreshed design must work cleanly across:

- Desktop
- Narrow laptop widths
- Mobile portrait

### Responsive priorities

- Keep input usable at all sizes
- Preserve citation readability
- Avoid forcing three simultaneous panels on small screens
- Collapse operational context before sacrificing chat readability

## Accessibility and Readability

The design should maintain:

- Sufficient color contrast
- Clear focus states
- Reasonable text sizes
- Comfortable spacing for dense Chinese text

The interface should not depend on faint borders or tiny labels to communicate structure.

## Implementation Scope

The redesign should primarily touch:

- `web/index.html`
- `web/style.css`
- `web/app.js`

Minor backend or schema changes are acceptable only if required to expose better UI state already available from the current system.

## Acceptance Criteria

The redesign is successful if:

- The page clearly feels more polished than the current demo-style UI
- The interface remains easy to use for indexing and asking questions
- Answers and sources feel visually connected
- The product no longer reads as a generic tool scaffold
- The layout works on both desktop and mobile without breaking the chat flow

## Risks and Mitigations

### Risk: Too close to ChatGPT

Mitigation:
Borrow layout clarity, not specific visual identity. Use a warmer palette, different typography, and an evidence-first interaction model.

### Risk: Too decorative for a tool

Mitigation:
Keep structure and controls restrained. Apply the literary tone mostly through typography, palette, and evidence presentation.

### Risk: Evidence panel becomes cluttered

Mitigation:
Limit default evidence previews and expand only on demand.

## Delivery Recommendation

Implement the refresh as a focused frontend-only redesign that preserves the current routes and payloads. The backend already supports the core workflow; the value now is in improving layout, tone, and evidence visibility without destabilizing the working RAG system.
