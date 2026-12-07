# text-import-chunking Specification

## Purpose

Defines TXT file import, encoding and content validation, and deterministic sentence-preserving text chunking for audiobook synthesis.

## Requirements

### Requirement: TXT File Import via File Dialog
The system MUST allow the user to select one or more `.txt` files through a native file dialog and display the active file name, path, and validation status before enqueueing.

#### Scenario: Importing a valid UTF-8 TXT file
- **WHEN** the user selects a readable `.txt` file encoded in UTF-8 containing non-whitespace text
- **THEN** the system accepts the file, displays its filename and computed chunk count, and enables adding it to the synthesis queue

#### Scenario: Importing a valid CP1251 TXT file
- **WHEN** the user selects a readable `.txt` file encoded in CP1251 containing Cyrillic text
- **THEN** the system decodes the text accurately into Unicode without mojibake and enables adding it to the synthesis queue

### Requirement: Input File Validation
The system MUST validate every imported file before creating a synthesis job and MUST reject missing, unreadable, empty, whitespace-only, non-UTF-8/CP1251, or binary files with an actionable error message.

#### Scenario: Rejecting an empty or whitespace-only TXT file
- **WHEN** the user selects a `.txt` file containing zero bytes or only whitespace characters
- **THEN** the system rejects the file, prevents job creation, and displays a clear validation error explaining that the file contains no speakable text

#### Scenario: Rejecting a binary or corrupted file renamed to TXT
- **WHEN** the user selects a file containing NUL bytes or undecodable binary content with a `.txt` extension
- **THEN** the system rejects the file, prevents job creation, and displays a validation error stating that the file is not valid plain text

### Requirement: Fixed Sentence-Preserving Text Chunking
The system MUST split validated text deterministically into chunks targeting 200 to 250 characters without breaking sentences across chunk boundaries, and MUST NOT expose any user override for the chunk size range.

#### Scenario: Splitting standard multi-sentence prose
- **WHEN** the system chunks a multi-sentence paragraph in Ukrainian, Russian, English, or German
- **THEN** each resulting chunk contains complete sentences ending on sentence punctuation (`.`, `!`, `?`, `…`) and stays within the 200 to 250 character target window whenever sentence length permits

#### Scenario: Preserving abbreviations, decimals, dates, and quotes
- **WHEN** the input text contains abbreviations (`м. Київ`, `т.д.`, `р.`, `Dr.`, `e.g.`), decimal numbers (`3.14`), dates (`10.05.2026`), or quoted dialogue (`«Привіт!» — сказав він.`)
- **THEN** the system MUST NOT split a sentence inside those tokens or detach closing quotation marks from their sentence

#### Scenario: Splitting an oversized single sentence
- **WHEN** a single sentence exceeds 250 characters
- **THEN** the system splits the sentence first on clause punctuation (`,`, `;`, `:`, `—`) and, if still over 250 characters, on word boundaries without ever splitting inside a word

#### Scenario: Preserving paragraph boundaries for synthesis pauses
- **WHEN** the input text contains blank-line paragraph separators
- **THEN** the system records paragraph-end metadata on the final chunk of each paragraph so downstream audio assembly applies a longer pause between paragraphs than between sentences
