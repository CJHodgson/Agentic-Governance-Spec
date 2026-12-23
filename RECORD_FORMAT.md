# Governed Artifact Record Format, version 2

**Status:** draft for review. **Applies to:** Layer 5 (audit integrity) of the Agentic Governance Layer specification.

This document describes the file that records governance decisions and the procedure that checks it, in enough detail for someone with no access to any existing implementation to write a verifier. It describes the format and the procedure only. It says nothing about how a decision is reached, how a file is stored or served, or how keys are kept.

All example values are synthetic. The machine-readable test vectors in [`test-vectors/record-format-v2.json`](test-vectors/record-format-v2.json) were produced by one implementation and reproduced by a second, independent one (see [Test vectors](#12-test-vectors)).

Contents: [1 Conventions](#1-conventions) · [2 The file](#2-the-file) · [3 Sections](#3-sections) · [4 Recipients and the content key](#4-recipients-and-the-content-key) · [5 Writer keys and signatures](#5-writer-keys-and-signatures) · [6 Integrity tree, version 2](#6-integrity-tree-version-2) · [7 The audit chain](#7-the-audit-chain) · [8 The decision record](#8-the-decision-record) (with [8.1 The resolution record](#81-the-resolution-record)) · [9 Policy bundle and graph-data hashes](#9-policy-bundle-and-graph-data-hashes) (with [9.1 The policy bundle's byte encoding](#91-the-policy-bundles-byte-encoding)) · [10 Integrity modes and witnesses](#10-integrity-modes-and-witnesses) · [11 The verification procedure](#11-the-verification-procedure) · [12 Test vectors](#12-test-vectors) · [13 Versioning and what this document does not cover](#13-versioning-and-what-this-document-does-not-cover)

---

## 1. Conventions

* **Bytes and integers.** Where a hash input is built from fields, integers are big-endian and fixed width: `u32(n)` is 4 bytes, `u64(n)` is 8 bytes. `lp(b)` ("length-prefixed") is `u32(len(b)) || b`. `||` is concatenation. A string is its UTF-8 bytes.
* **Hash.** `SHA256(x)` is SHA-256 (FIPS 180-4). Every hash in this format is SHA-256. Digests are 32 bytes, written in lower-case hex wherever this document shows or compares text.
* **Domain strings.** Several hashes begin with a fixed ASCII string that keeps one use of a hash from being mistaken for another. They are literal values, reproduced exactly, and are opaque: they are not names to be looked up. Each appears in the section that uses it.
* **Enumerations** are given by number where a number is hashed, and by name in the JSON documents in the sections.
* **"Must" and "should".** *Must* is a requirement for a verifier to give a correct answer. *Should* is advice.

## 2. The file

A governed artifact is one file: the Protocol Buffers (proto3) binary encoding of the message `Artifact` below, with no header, trailer or framing around it. Field numbers are part of the format.

```proto
syntax = "proto3";

message Artifact {
  uint32          format_version        = 1;   // 2 for this document
  string          artifact_id           = 2;   // a UUID, lower-case, 8-4-4-4-12
  int64           created_at_unix_nanos = 3;
  IntegrityMode   integrity_mode        = 4;
  AlgorithmParams algorithm_params      = 5;
  bytes           audit_chain_head      = 6;   // empty when the chain has no entries
  repeated RecipientHeader recipients   = 7;
  IntegrityTree   integrity_tree        = 8;
  Signature       signature             = 9;   // the seal: signs integrity_tree.root_hash
  repeated Section sections             = 10;
}

enum IntegrityMode {
  INTEGRITY_MODE_UNSPECIFIED = 0;
  INTEGRITY_MODE_E = 1;   // embedded: the chain is signed and hash-linked
  INTEGRITY_MODE_H = 2;   // reserved
  INTEGRITY_MODE_W = 3;   // witnessed by write-once storage (section 10)
  INTEGRITY_MODE_P = 4;   // reserved
}

message AlgorithmParams {
  SignatureAlgorithm signature_algorithm = 1;
  KemAlgorithm       kem_algorithm       = 2;
  HashAlgorithm      hash_algorithm      = 3;
}
enum SignatureAlgorithm {
  SIGNATURE_ALGORITHM_UNSPECIFIED = 0;
  SIGNATURE_ALGORITHM_ML_DSA_65_ED25519_HYBRID = 1;   // the only algorithm defined for use
  SIGNATURE_ALGORITHM_SLH_DSA_SHA2_128S = 2;          // reserved
}
enum KemAlgorithm {
  KEM_ALGORITHM_UNSPECIFIED = 0;
  KEM_ALGORITHM_ML_KEM_768_X25519_HYBRID = 1;         // X-Wing, section 4
  KEM_ALGORITHM_STUB_X25519 = 255;                    // development only: an artifact naming it is never valid
}
enum HashAlgorithm {
  HASH_ALGORITHM_UNSPECIFIED = 0;
  HASH_ALGORITHM_SHA3_256 = 1;                        // reserved
  HASH_ALGORITHM_SHA256 = 2;                          // written by every writer
}

message RecipientHeader {
  string recipient_id                    = 1;   // a label, not checked
  bytes  recipient_public_key_fingerprint = 2;  // section 4
  bytes  ml_kem_ciphertext               = 3;   // 1088 bytes
  bytes  x25519_ephemeral_public_key     = 4;   // 32 bytes (the X25519 part of the KEM ciphertext)
  bytes  wrapped_content_key             = 5;   // section 4
  int64  added_at_unix_nanos             = 6;
}

message IntegrityTree {
  bytes root_hash                          = 1;
  repeated SectionHash     section_hashes      = 2;
  repeated HeaderFieldHash header_field_hashes = 3;
}
message SectionHash     { SectionType section_type = 1; bytes hash = 2; }
message HeaderFieldHash { string field = 1;             bytes hash = 2; }

message Signature {
  SignatureAlgorithm algorithm = 1;
  bytes pq_signature           = 2;   // ML-DSA-65, 3309 bytes
  bytes classical_signature    = 3;   // Ed25519, 64 bytes
  bytes signer_key_fingerprint = 4;   // section 5
}

enum SectionType {
  SECTION_TYPE_UNSPECIFIED = 0;
  SECTION_TYPE_GRAPH_DATA = 1;
  SECTION_TYPE_SYSTEM_REGISTRY = 2;      // reserved: not written by this version
  SECTION_TYPE_AUDIT_CHAIN = 3;
  SECTION_TYPE_ATTESTATION_CHAIN = 4;    // reserved
  SECTION_TYPE_METADATA = 5;
  SECTION_TYPE_POLICY_BUNDLE = 6;
  SECTION_TYPE_RESERVED_SEGMENT = 7;     // reserved
}
message Section {
  SectionType section_type    = 1;
  bytes       encrypted_payload = 2;   // ciphertext followed by the 16-byte GCM tag
  bytes       nonce             = 3;   // 12 bytes
  uint32      schema_version    = 4;   // 1
}
```

The messages that appear *inside* sections are in [section 3](#3-sections) and [section 7](#7-the-audit-chain).

**Version.** `format_version` must be 2. Version 1 files left `format_version`, `artifact_id` and `created_at_unix_nanos` outside the integrity seal; they are not accepted, and a verifier must not check them under a weaker rule.

**Sections present.** An artifact written under this version has exactly four sections: `GRAPH_DATA` (1), `AUDIT_CHAIN` (3), `METADATA` (5) and `POLICY_BUNDLE` (6). A writer produces at most one section of each type. The integrity tree orders sections by type only, so the order of two sections of one type is undefined: a verifier **must report a file with two sections of one type INVALID**, even when its integrity tree and seal are consistent. A verifier that cannot find a required section cannot verify the file and must not report it valid.

**Unrecognised content.** A field number that is not in the messages of this document, or an enum value that is not listed in them, is *unrecognised*. Protocol Buffers parsers skip such fields, and the integrity tree does not cover them, so a verifier cannot tell whether they were written by a newer version of the format or added afterwards. A verifier therefore **must not report a file with unrecognised content VALID, and must not report it INVALID on that ground alone**: it carries on with every check below on what it does recognise, and if nothing else fails the outcome is **NOT VERIFIED** (the file may be in a newer format than the verifier supports). The same applies to the JSON documents of section 3.2: a field in a section that is not in that section's message is unrecognised. (The decision record of section 8 is different: it gains optional fields without a change of schema, and unknown fields in it are ignored.)

## 3. Sections

### 3.1 Encryption

Each section's plaintext is encrypted with **AES-256-GCM** (NIST SP 800-38D) under the artifact's 32-byte *content key* (section 4), with the 12-byte `nonce` of that section, no additional authenticated data, and the standard 128-bit tag appended to the ciphertext. `encrypted_payload` is that ciphertext-and-tag. A nonce is never used twice under one content key. A section that does not decrypt (tag failure) is not an artifact that can be verified.

The integrity tree (section 6) hashes the **encrypted** form, so a file's integrity can be checked without the content key; reading the chain, the policy bundles and the metadata needs it.

### 3.2 Plaintext encoding

Each section's plaintext is the **JSON** form of a Protocol Buffers message, in the canonical Protobuf JSON mapping: field names in lower camel case (`prevHeadHash`), 64-bit integers as decimal **strings** (`"sequenceNumber":"1"`), `bytes` as standard base64 with padding, enums by name, fields at their default value omitted, any amount of white space between tokens. A reader should accept both the lower-camel and the original field names, must accept any white space, and must not rely on byte-for-byte identity of the JSON text: no hash in this format is taken over it. Hashes are taken over field *values*, as set out below.

| Section | Type | Message |
|---|---|---|
| `METADATA` | 5 | `Metadata` |
| `POLICY_BUNDLE` | 6 | `PolicyBundleSet` |
| `GRAPH_DATA` | 1 | `GraphData` |
| `AUDIT_CHAIN` | 3 | `AuditChain` (section 7) |

```proto
message Metadata {
  string content_schema_version = 1;          // "1"
  map<string, string> attributes = 2;
}
message PolicyBundleSet { repeated PolicyBundle bundles = 1; }
message PolicyBundle {
  bytes  bundle_hash             = 1;   // SHA-256 of bundle_data, 32 bytes
  bytes  bundle_data             = 2;   // the policy bundle, as bytes; its byte encoding is in section 9.1; its modules are not interpreted here
  string version_label           = 3;
  int64  activated_at_unix_nanos = 4;
  int64  superseded_at_unix_nanos = 5;  // 0 while in force
}
message GraphData {
  repeated Node         nodes         = 1;
  repeated Relationship relationships = 2;
}
message Node {
  string node_id = 1;
  repeated string labels = 2;
  map<string, PropertyValue> properties = 3;
}
message Relationship {
  string relationship_id = 1;
  string type            = 2;
  string start_node_id   = 3;
  string end_node_id     = 4;
  map<string, PropertyValue> properties = 5;
}
message PropertyValue {
  oneof value {
    string       string_value = 1;
    int64        int_value    = 2;
    double       double_value = 3;
    bool         bool_value   = 4;
    bytes        bytes_value  = 5;
    PropertyList list_value   = 6;
  }
}
message PropertyList { repeated PropertyValue values = 1; }
```

`GRAPH_DATA` holds the reference data the decisions were made against (what a data set was collected for, where it may be held, and similar). Its meaning is defined by the layer that uses it; for this document it is a message that must hash as set out in [section 9](#9-policy-bundle-and-graph-data-hashes).

### 3.3 Metadata attributes

Two attribute keys have a defined meaning:

| Key | Value |
|---|---|
| `enrolled_signing_key_fingerprints` | The fingerprints (section 5) of the writer signing keys enrolled for this artifact: lower-case hex, comma-separated, no spaces. |
| `graph_data_history/<hex>` | A superseded `GRAPH_DATA` message: the standard base64 of its canonical encoding (section 9), where `<hex>` is the SHA-256 of those bytes. One attribute per superseded version. |

Other attributes are allowed and are ignored by a verifier (an attribute key is data, not a field of the message).

## 4. Recipients and the content key

The content key is a random 32-byte value made for one artifact. It is never stored in the clear: each recipient has a `RecipientHeader` holding the key encapsulated to that recipient. A verifier needs a recipient's private key to read the chain.

**Recipient key.** A recipient holds an **X-Wing** key pair (draft-connolly-cfrg-xwing-kem-09: ML-KEM-768 combined with X25519). The public key is 1216 bytes (`pk_M || pk_X`, 1184 and 32). The recipient fingerprint is

```
SHA256( "truc-recipient-key/X-Wing/" || public_key )
```

**Header.** `recipient_public_key_fingerprint` is that fingerprint. `ml_kem_ciphertext` (1088 bytes) and `x25519_ephemeral_public_key` (32 bytes) are the two parts of the X-Wing ciphertext (their concatenation is the draft's 1120-byte `ct`). The shared secret `ss` (32 bytes) is the draft's `Decapsulate(ct, sk)`.

**Unwrapping.** With `fp` the recipient fingerprint and `D = "lgt.io/truc/v1/content-key-wrap"`:

```
wrapping_key = HKDF-SHA256( ikm = ss, salt = (none), info = D || "/key/" || hex(fp), length = 32 )   # RFC 5869
aad          = D || "/aad/" || for each of fp, ml_kem_ciphertext, x25519_ephemeral_public_key, in that order:
                                  decimal(len) || ":" || bytes
wrapped_content_key = nonce(12) || AES-256-GCM-seal( wrapping_key, nonce, content_key, aad )   # 12 + 32 + 16 = 60 bytes
```

`decimal(len)` is the length in ASCII decimal digits; `hex(fp)` is lower case. HKDF with no salt uses a salt of 32 zero bytes (RFC 5869, section 2.2). Opening the header is the reverse: split off the 12-byte nonce, decrypt with the wrapping key and `aad`, and require 32 bytes of plaintext. A header that does not open under the recipient key is a failure to read the artifact.

**Consistency.** If `algorithm_params.kem_algorithm` is 1, every recipient header must carry a non-empty `ml_kem_ciphertext`; a header without one misstates the protection and makes the artifact invalid. Value 255 marks development use only; an artifact naming it is never valid. Value 0 is invalid, and a value not listed in section 2 is unrecognised content.

## 5. Writer keys and signatures

The writer signs with a **hybrid** key: an Ed25519 key (RFC 8032) and an ML-DSA-65 key (FIPS 204). A signature is valid only if **both** halves verify, over the same message. Neither half alone is accepted.

* Ed25519: public key 32 bytes, signature 64 bytes, the "pure" scheme with no context.
* ML-DSA-65: public key 1952 bytes, signature 3309 bytes, the pure `ML-DSA.Sign` interface with the **empty context string**.
* **Fingerprint** of a signing key: `SHA256( ed25519_public_key || ml_dsa_65_public_key )`, 32 bytes. It is what `Signature.signer_key_fingerprint` carries and what `enrolled_signing_key_fingerprints` lists.
* **Signature message.** A signature in the file signs one of two messages and nothing else: the 32-byte `integrity_tree.root_hash` (the seal, section 6), or the entry-signature message of section 7. The two are built differently, so one can never stand for the other.

**Trust anchor.** The verifier's trust in a signature comes from a writer public key it holds already, obtained from the writer by some other route. It does not come from the file. The file lists enrolled fingerprints (3.3), and a verifier requires that the key it holds is enrolled, but a file that names a key does not establish that the key is the right one.

A signature in the file is checked as follows: `signer_key_fingerprint` equals the fingerprint of the trust-anchor key; `Signature.algorithm` equals `algorithm_params.signature_algorithm` in the header and both are 1; then Ed25519 and ML-DSA-65 both verify over the message. A signature that carries no real signature (a development placeholder) is never valid.

For exchanging the trust anchor, one implementation uses a small JSON file; it is informative, and a verifier may take the keys in any form:

```json
{ "format": "truc-public-key/v1", "algorithm": "ML-DSA-65+Ed25519",
  "fingerprint": "<64 hex>", "ed25519": "<base64, 32 bytes>", "ml_dsa_65": "<base64, 1952 bytes>" }
```

## 6. Integrity tree, version 2

The tree makes any change to a section's encrypted bytes, or to a header field below, change a single 32-byte **root**, which the writer signs (the seal). It is recomputed from the file alone.

**Section hash.** For a section `s`:

```
H_s = SHA256( u32(section_type) || lp(nonce) || u32(schema_version) || lp(encrypted_payload) )
```

**Content root.** Sort the sections by `section_type`, ascending. The leaves are the `H_s` in that order. Combine leaves pairwise: `SHA256(left || right)`; when a level has an odd number of nodes, the last node is paired with **itself**; repeat on the results until one node remains. That node is the content root. With **no sections**, the content root is `SHA256("lgt.io/truc/v1/integrity-tree/empty-sections")`. With one section, the content root is that section's hash.

**Header fields.** Six header fields are covered, each hashed on its own, in this fixed order. With `DF = "lgt.io/truc/v2/integrity-tree/header-field"`:

```
F_name = SHA256( DF || lp(name) || lp(value) )
```

| # | name | value |
|---|---|---|
| 1 | `format_version` | `u32(format_version)` |
| 2 | `artifact_id` | the string's UTF-8 bytes |
| 3 | `created_at` | `u64(created_at_unix_nanos)` (the two's-complement bits of the signed value) |
| 4 | `integrity_mode` | `u32(integrity_mode)` |
| 5 | `algorithm_params` | `u32(signature_algorithm) || u32(kem_algorithm) || u32(hash_algorithm)` |
| 6 | `audit_chain_head` | the `audit_chain_head` bytes (empty for an empty chain) |

`header_hash = SHA256( F_1 || F_2 || F_3 || F_4 || F_5 || F_6 )`.

**Root.**

```
root_hash = SHA256( content_root || header_hash )
```

**What the file stores.** `integrity_tree.root_hash` is the root. `section_hashes` lists `(section_type, H_s)` for each section in ascending type order, and `header_field_hashes` lists the six `(name, F_name)` pairs in the order above. Only the root is signed. A verifier recomputes all three and requires them to be equal to the stored values: the per-item hashes are not signed, but a file whose stored per-item hashes differ from a recomputation has been altered. When the roots differ, the per-item hashes are a way to say which header field or section changed; they are advice, never proof.

**What the tree does not cover.** `recipients`, `integrity_tree` and `signature` are outside the tree (the first must be able to change when a recipient is added; the other two are its output). The seal signature covers the tree, and so the sections and the six fields, and nothing more.

**Worked example.** The vector file gives an artifact with four sections. Its header fields hash (in order) to `681ab620…`, `0273a78e…`, `3e4769e3…`, `920a241d…`, `22759af6…` and `737333ee…`. Its sections of types 1, 3, 5 and 6 hash to `3c673efd…`, `b8245b29…`, `f23c6388…` and `04d85142…`. The root is `121220ca013b7c4deec3d9147374894cdbcbbdcc9b41bf91b436f312e7e16fc1`. An artifact with the same header and no sections has a root of `cf291061cd1cabcfe52a6554728b7e8b03dee56a693eeeeaf19deeb87b16a1c2`.

## 7. The audit chain

The `AUDIT_CHAIN` section is the ordered record of decisions. Entries are appended and never rewritten; each commits to the one before it.

```proto
message AuditChain { repeated AuditChainEntry entries = 1; }

message AuditChainEntry {
  uint64          sequence_number        = 1;   // 1, 2, 3, ... with no gaps
  bytes           prev_head_hash         = 2;
  bytes           entry_hash             = 3;
  IntegrityMode   integrity_mode         = 4;
  int64           recorded_at_unix_nanos = 5;
  DecisionPayload decision               = 6;
  WitnessProof    witness_proof          = 7;   // outside entry_hash (section 10)
  ExecutionEvidence execution_evidence   = 8;   // outside entry_hash; not interpreted here
  Signature       signature              = 9;   // section 5
}
message DecisionPayload {
  oneof payload {
    bytes inline_decision           = 1;   // the decision record (section 8), JSON
    bytes graph_data_reference_hash = 2;   // a 32-byte reference; its meaning is outside this document
  }
}
message WitnessProof {
  oneof proof {
    TpmAttestation         tpm_attestation        = 1;   // reserved (mode H)
    WormReceipt            worm_receipt           = 2;   // mode W, section 10
    TransparencyLogProof   transparency_log_proof = 3;   // reserved (mode P)
  }
}
message WormReceipt {
  string object_version = 1;
  int64  retention_until_unix_nanos = 2;
  string lock_mode = 3;
  string storage_identity = 4;
  string bucket = 5;
  string object_key = 6;
  string etag = 7;
}
// TpmAttestation, TransparencyLogProof and ExecutionEvidence hold opaque bytes and are not part of verification in this version.
```

**Genesis head.** The `prev_head_hash` of entry 1 is

```
GENESIS = SHA256( "lgt.io/truc/v1/audit-chain/genesis" )
```

**Entry hash.** For entry `e`:

```
entry_hash = SHA256(
    u64(sequence_number) ||
    lp(prev_head_hash)   ||
    u32(integrity_mode)  ||
    u64(recorded_at_unix_nanos) ||
    D )
```

where `D` is `0x01 || lp(inline_decision)` for an inline decision, `0x02 || lp(graph_data_reference_hash)` for a reference, and the single byte `0x00` if neither is set (a verifier treats an entry with no decision as invalid). `witness_proof`, `execution_evidence` and `signature` are not in the entry hash, so a witness receipt or evidence can be attached after an entry is written without changing it.

**Links.** Entry `i` (counting from 1) must have `sequence_number = i`, `prev_head_hash` equal to the previous entry's `entry_hash` (`GENESIS` for entry 1), and an `entry_hash` equal to the recomputation above. Every break is reported, not only the first.

**Head.** The artifact header's `audit_chain_head` must be empty when the chain has no entries, and otherwise equal to the last entry's `entry_hash`. (The genesis head is never stored in the header.) The header field is under the seal, so a chain that was cut short, or a header whose head was removed, is caught here.

**Entry signature.** The writer signs, for each entry, the message

```
M_entry = "lgt.io/truc/v1/audit-chain/entry-signature" || lp(artifact_id) || entry_hash
```

so an entry signed for one artifact does not verify in another, even under the same key. Verify with the rule in section 5.

**Worked example.** The first entry in the vector file has sequence number 1, `prev_head_hash` = `GENESIS` = `9e2f687b…6a73`, mode 1, time `1767323051000000000` and a 402-byte inline decision. Its `entry_hash` is `c7500bb0ad5f5d3f2bbc2c0aa6534b56c6dc129a300c2a9029621e54a5e5cde4`. The second entry's `prev_head_hash` is that value; its own hash, `b1f206e7…f8a0`, is the artifact's `audit_chain_head`. A third entry in the vector uses the reference form (`0x02`) so that the hash of that form can be tested; no writer of this version produces it (see step 10 of the procedure).

## 8. The decision record

An `inline_decision` is a JSON document (UTF-8, any white space; the bytes are what the entry hash covers). It records one decision. The fields a verifier reads are `schema`, `agent_id`, `policy_bundle_sha256` and `graph_data_sha256`; the others are listed so the record can be read:

| Field | Meaning |
|---|---|
| `schema` | `"truc.decision/v2"` (current), `"truc.decision/v1"` (read, no longer written), or `"truc.resolution/v1"` (section 8.1). A value not listed here is unrecognised. |
| `agent_id` | The identity of the caller who proposed the action. **Required in v2, forbidden in v1.** A v1 record is read as written by the agent `"cli"`. |
| `decided_at` | RFC 3339, UTC, nanosecond precision. |
| `action_sha256` | SHA-256 (hex) of the proposed-action document exactly as received. |
| `action` | The proposed action in typed form, absent if the document was rejected. |
| `action_error`, `action_error_code`, `action_raw` | Why a document was rejected, a stable code for it, and the rejected bytes (base64, when small). |
| `context` | The information the decision was made on, or `null` when none could be assembled. Its content is defined by the layer that makes the decision. |
| `policy_bundle_sha256` | Hex SHA-256 of the policy bundle evaluated, or the literal `policy-bundle-unavailable` when none could be loaded. |
| `graph_data_sha256` | Hex SHA-256 of the `GRAPH_DATA` in force (section 9). |
| `verdict` | `ALLOW`, `ESCALATE` or `REFUSE`. |
| `reasons` | A list of strings. |

A verifier must ignore fields it does not know: records gain optional fields without a change of `schema`, and an older record never has them. It must not require the others to be present, other than as stated.

**Unrecognised schema.** An entry whose decision record names a `schema` value this version does not list is **NOT VERIFIED**, "requires a newer reader": it is not reported invalid on that ground, and not reported valid. The entry-level checks of section 7 (sequence, links, entry hash, signature) still run and can still make the entry, or the file, invalid on their own account; only the checks that read the record's fields are skipped for it.

### 8.1 The resolution record

An `inline_decision` may instead record a **resolution**: a human decision on an escalated action, the marker that turns on case tracking from a point in the chain, or the record that a case's expiry passed or that an agent's retry consumed it. The entry that holds a resolution is an ordinary `AuditChainEntry` (section 7): the entry hash, the signed message and the chain links are unchanged; only the content of `inline_decision` differs, under the schema `truc.resolution/v1`.

Terms used below:

* A **case** is one `ESCALATE` decision record (section 8) together with every resolution entry that names it by `case_entry_hash`.
* An **approver** is the party a resolution records in `approver.id`.
* A **principal** identifies the person, or the accountable team, behind an id, so that one person holding several ids is treated as one party: approvers within a case must have distinct principals, and an approver's principal must differ from the escalating agent's. A principal is never a role.

A resolution is a JSON document, encoded as in the opening paragraph of section 8. A writer writes these fields in the order given, omitting any not present for the `kind`; a reader accepts any white space between them, but — unlike the decision record of section 8 — reads the record itself strictly (see "Strict reading" below).

| Field | Meaning |
|---|---|
| `schema` | `"truc.resolution/v1"`. |
| `kind` | `cases_enabled`, `approve`, `reject`, `expire`, `release`, or `release_refused`. |
| `case_entry_hash` | Present on every kind but `cases_enabled`. The `entry_hash` (section 7) of the `ESCALATE` decision record this resolution concerns. |
| `case_sequence` | Present wherever `case_entry_hash` is. That entry's `sequence_number`. |
| `action_sha256` | Present wherever `case_entry_hash` is. Copied from the escalation record: binds the resolution to the exact proposed-action bytes it concerns. |
| `agent_id` | Present wherever `case_entry_hash` is. The escalation's `agent_id`. |
| `agent_principal` | Present, optionally, on `approve` and `reject`. The escalating agent's principal at the time. |
| `approver` | Present on `approve` and `reject`. An object `{id, principal?}`: opaque identifiers, never a name or an email address. |
| `decision` | Present on every kind but `cases_enabled`: `APPROVE` (on `approve`), `REJECT` (on `reject`), `REFUSE` (on `expire` and `release_refused`), or `ALLOW` (on `release`). |
| `reason` | Present on `expire`: `case_expired`. Present on `release_refused`: `policy_refuses_at_release` or `new_escalation_reasons`. |
| `reason_code` | Present on `approve` and `reject`: one of `within_mandate`, `checked_with_owner`, `insufficient_evidence`, `outside_mandate`, `agent_or_mapping_change_needed`, `other`. |
| `comment_sha256` | Present, optionally, on `approve` and `reject`. SHA-256 of a random 128-bit value followed by a comment; neither the comment nor that value is part of this format. |
| `decided_at` | Present on `cases_enabled`, `approve`, `reject` and `expire`. RFC 3339, UTC, the `Z` suffix, nanosecond precision where given; any other offset is invalid. |
| `approvals_required` | Present on `approve` and `reject`: `1` or `2`, copied from the policy bundle that raised the case. |
| `approval_entry_hashes` | Present on `release` and `release_refused`: the entry hashes of the `approve` resolutions relied on. |
| `released_at` | Present on `release` and `release_refused`, in the same form as `decided_at`. |
| `reevaluation` | Present on `release` and `release_refused`: an object `{policy_bundle_sha256, graph_data_sha256, params, verdict, reasons}` holding the policy result computed again at release, where `params` holds `{confidence_threshold, trip_threshold, window_seconds, agent_action_cap?, escalation_target}`, the governance parameters that computation used. |

**Strict reading.** A resolution record is read strictly, unlike the decision record of section 8: a key not in the table above, a duplicate key, or two keys differing only by letter case make the entry **invalid**, not merely unrecognised. A field added later takes a new `schema` value (`truc.resolution/v2`, and so on); a reader built before that addition does not recognise it and reports the entry NOT VERIFIED under section 8's rule, rather than silently reading the record without the new field. The reason for the stricter rule: silently ignoring an unknown field in a record of a human decision could mean ignoring a limit that decision placed on it.

**Expiry** is elapsed time, not a calendar offset: `expires_at` is `decided_at` of the escalation plus a number of seconds configured in the policy bundle that raised the case.

**Kinds.** `cases_enabled` marks the point in the chain after which an `ESCALATE` decision record starts a case; it occurs at most once. `approve` and `reject` record an approver's decision on a case. `expire` records that a case's expiry passed with no terminal resolution. `release` records that the agent's retry of the identical action consumed a satisfied approval, after the policy was evaluated again; `release_refused` records the same retry when that re-evaluation's verdict is `REFUSE`, or is `ESCALATE` with a reason the escalation did not record (reasons compared as exact strings; an `ESCALATE` with no reasons counts as a new one).

**Linkage.** `case_entry_hash` names the escalation by its entry hash — a chain position and a content commitment together. Every resolution comes after its escalation in chain order, and after the marker. `case_sequence`, `action_sha256` and `agent_id` equal the escalation's. A resolution for a case that already has a terminal resolution (a `reject`, an `expire`, or a `release` or `release_refused`) is invalid. Ordering within a case otherwise follows chain order only: checking a resolution's time against the case's expiry needs the policy bundle that set it (see "Expiry" above), and so is one of the informative checks below, not a structural one.

**Checks a reader that understands this schema makes**, for every resolution entry, in addition to the entry-level checks of section 7: the named escalation exists, precedes the resolution, is an `ESCALATE` decision record, and its entry hash equals `case_entry_hash`; `case_sequence`, `action_sha256` and `agent_id` agree with it; the case has exactly one `cases_enabled` marker before it; a resolution's `decision`, and its `reason` where present, match its `kind` as the table above states — a mismatch is invalid; an `approve` count for the case never exceeds `approvals_required`; approvers within a case hold distinct ids and distinct principals (where an approver has no principal, its id is used in its place); no approver is the escalating agent, and no approver's principal equals the entry's `agent_principal` (where the entry has no `agent_principal`, the agent's id is used in its place); a `release` or `release_refused` names exactly `approvals_required` `approve` entries of the case, at most once per such entry, and none after an `expire` or a `reject`; a `release` whose `reevaluation.verdict` is `REFUSE` is invalid; and `reevaluation`'s `policy_bundle_sha256` and `graph_data_sha256`, where present, resolve as in section 9.

**Checks that need re-running a decision are informative** (section 13): comparing `approvals_required` against the policy bundle that raised the case; checking `decided_at` and `released_at` against the case's expiry, computed from that same bundle, requiring `approve`, `reject`, `release` and `release_refused` to be recorded at or before it and `expire` at or after it; and re-running the policy bundle and graph data a `release` or `release_refused` names to confirm its recorded verdict and reasons match. A reader that performs these and finds a mismatch should report it, but a reader that does not is still a conforming reader of this format.

## 9. Policy bundle and graph-data hashes

**Policy bundle.** `bundle_hash` is `SHA256(bundle_data)`. Every `policy_bundle_sha256` a record names must be the hash of a bundle held in `POLICY_BUNDLE`, whose stored bytes hash to it, except the literal `policy-bundle-unavailable`. A bundle whose stored bytes do not hash to its `bundle_hash` is an error whether or not a record names it.

**The bytes of a bundle.** Section 9.1 gives the encoding of `bundle_data` and the rules for a bundle that is not in it.

**Graph data: the canonical encoding.** `graph_data_sha256` is `SHA256` of the **canonical protobuf encoding** of the `GraphData` message in force. This is the one place where a verifier must *write* a protobuf, not read one, so the encoding is fixed here. It is the ordinary proto3 binary encoding with these rules:

1. Fields are written in ascending field-number order.
2. A field holding its default value is omitted (an empty string, `0`, `false`, an empty list, an unset message), **except** a field inside a `oneof`, which is written whenever it is set, even at its default: a `bool_value` of `false` is written, as the two bytes `0x20 0x00`.
3. Repeated scalar fields are not used here; repeated messages and strings are written one element at a time, each list in the order set for it: `nodes` and `relationships` in the order fixed under "The order of nodes and relationships" below, and `labels` and `PropertyList.values` in the order the writer was given them (that order is part of the data).
4. A `map` is written as a repeated entry message (`key` = field 1, `value` = field 2), the entries **sorted by key** in ascending order of the keys' UTF-8 bytes. A map entry is written even when its value is empty.
5. A nested message is written as a length-delimited field, its fields under the same rules.
6. Integers use the shortest varint; a negative `int64` is written as ten bytes (the two's-complement 64-bit value). A `double` is 8 bytes, little-endian IEEE 754. No unknown fields.

**The order of nodes and relationships.** The rules above fix how each element is written; these fix the order of the elements, so that the same facts give the same bytes.

* **What is hashed.** For the current `GRAPH_DATA` section, what appears in the record is JSON (section 3.2), not `GraphData` bytes: a verifier writes the values of that JSON by the rules above, taking `nodes` and `relationships` in the order their JSON arrays give them, and hashes the bytes that result. For a superseded graph (`graph_data_history/<hex>`, section 3.3), what appears is base64, and the bytes are the decoded base64, hashed as they are. In both cases a verifier never re-orders nodes or relationships, and never sorts, groups or de-duplicates them. A graph that is not in the order below still hashes, and still verifies, as recorded: the order binds writers, not verifiers.
* **What a writer writes.** A writer writes the `nodes` and `relationships` of every `GraphData` it emits in the order below, whether it built the graph afresh or took it, wholly or in part, from an earlier graph: it sorts at write time and does not copy an earlier order. Two writers holding the same facts then write the same bytes. A writer does not write two nodes with the same `node_id`, or two relationships with the same `relationship_id`, so the order is total.
* **The kind of a node** is its first label (`labels[0]`); a node with no labels has the empty kind. Kinds are compared exactly, as UTF-8 bytes (`Dataset` is not `dataset`).
* **Nodes** are written in four groups, in this order:
  1. kind `Dataset`, in ascending `node_id`;
  2. kind `System`, in ascending `node_id`;
  3. kind `Operation`, in ascending value of the string property `system_id`, then, within one `system_id`, ascending value of the string property `operation_id`, then (only if both are equal) ascending `node_id`. The order is by those two properties and **not** by the `node_id` as a whole. A missing property, or one that is not a `string_value`, counts as the empty string;
  4. nodes of any other kind, in ascending kind (the first label), then ascending `node_id` within a kind.
* **Relationships** are written after all nodes, in ascending `relationship_id`.
* **"Ascending"** means a bytewise comparison of the UTF-8 encoding of the two strings, byte by byte as unsigned values; a string that is a prefix of another comes first. There is no case folding, no Unicode normalisation and no locale. So `E-10` comes before `E-2`, and `DS-0003` before `ds-0001`.

*Why operations go by `system_id`, then `operation_id`.* Take systems `a` and `a-b`, each with an operation `x`. If node ids were composed as `operation:<system>/<operation>`, the nodes would be `operation:a/x` and `operation:a-b/x`. Ordered by node id, `-` (0x2D) sorts before `/` (0x2F), so `operation:a-b/x` would come first. Ordered by `system_id`, then `operation_id`, `a` is a prefix of `a-b` and comes first, so `operation:a/x` is first. The two orders give different bytes and different hashes, and the rule above is the second.

The vector file gives three graphs. The first is small, with canonical bytes and hash (`6707450811ca60cef6821f5d7a72d5a4c2a4d43ebde907f49ee088a7c08c5718`). The second (`graph_data_ordered`) has several nodes of each of the three named kinds, nodes of two other kinds, and three relationships, written in the order above, with its hash (`129b6af156e8b038c6c47b4c0e35b8683e1e03c14d7cf7ec42fd4cc5110b2000`) and three reordered encodings of the same facts with their (different) hashes. The third (`graph_data_ordered_edge_cases`) covers the cases the rule already decides: Operation nodes with a missing and with a non-string `system_id` (each counts as the empty string, so they come first among the operations), a node with no labels (the empty kind), and a node whose kind is the lower-case `dataset` (not `Dataset`, so it is not in the Dataset group), with three reordered encodings, each with a different hash. A writer built on a Protocol Buffers library with a *deterministic* serialisation option should check it against all three: deterministic serialisation is not guaranteed to be the same across libraries, and does not fix the order of repeated elements.

**Resolving a recorded hash.** A record's `graph_data_sha256` resolves if it equals the hash of the artifact's current `GRAPH_DATA`, or if `METADATA` holds an attribute `graph_data_history/<that hash>` whose base64 decodes to bytes that hash to the same value. A history entry whose bytes do not hash to their key is an error.

**The current graph is tied to the last decision.** The `graph_data_sha256` of the **last decision record** — the last entry whose inline decision is a decision record (section 8), skipping any resolution (section 8.1) that follows it — must equal the hash of the current `GRAPH_DATA`, and must not be empty. Without this, an altered current graph would still appear to resolve through the earlier versions kept in the history. A resolution's `reevaluation.graph_data_sha256` (section 8.1), where present, resolves by the rule just above: against the current `GRAPH_DATA` or an entry in `graph_data_history`, not against this last-decision rule.

### 9.1 The policy bundle's byte encoding

This subsection says what `bundle_data` is, so that a verifier can recompute the bytes from a set of modules and can read the modules out of a stored bundle (to find the format marker). It describes the format only. How a bundle is evaluated, what its policy modules and manifests mean, and how a decision is re-run from it are outside this document (section 13, "Not covered here"). A verifier that holds `bundle_data` can already hash it (section 9); it needs this encoding only to recompute the bytes or to read the modules.

**The encoding.** A bundle is a set of named modules. A module has a name and a source, each a sequence of bytes: a name is UTF-8, and a source is the file's bytes (for policy and JSON modules, UTF-8 text). `bundle_data` is the concatenation, over the modules in ascending order of their names, of

```
lp(name) || lp(source)
```

with `lp` and `u32` as in section 1: `lp(x) = u32(len(x)) || x`, and `u32` is a 4-byte big-endian unsigned integer.

* **Order.** Names are compared as byte strings, by the bytewise order of their UTF-8 encoding, a shorter name first when it is a prefix of a longer one. One set of modules therefore has one encoding and one hash, whatever order the files were read in.
* **No count, separator, header or trailer.** The sequence ends where the bytes end. A decoder reads pairs until no bytes remain.
* **Names are unique.** Two modules with one name make the bundle not in the encoding (below), so that a later module cannot silently replace an earlier one.
* **Length limit.** A length is at most 4194304 (4 MiB). A decoder rejects a larger declared length before it reads or allocates anything.
* **In the encoding.** A byte string is *in the encoding* only if it decodes completely and strictly: every length and field is whole (nothing is truncated), no bytes remain after the last complete pair, the names are unique, and every length is within the limit. Any other byte string is *uninterpreted*.
* **The hash.** `bundle_hash = SHA256(bundle_data)`, and a record's `policy_bundle_sha256` is its lower-case hex. Nothing else is hashed: not the names alone, and not a separate manifest.

The encoding does not interpret a module. *Informative:* a bundle holds the policy modules (`*.rego`), the rule-set manifests (`ruleset.<id>.json`), the core parameters (`core-params.json`) and the format marker; each is hashed as it is.

**The marker.** A bundle in the format of this document holds one module named `truc.bundle.json` whose source is exactly the 27 bytes

```
{"schema":"truc.bundle/v1"}
```

with no white space. *Informative:* a writer adds that module when its set of modules has none and keeps one that is already there, so decoding a stored bundle and encoding its modules again gives the same bytes and the same hash.

**Classifying a stored bundle.** The stored bytes are classified in this order:

| The stored bundle | Outcome |
|---|---|
| is **not in the encoding**: it is truncated (a length or a field runs past the end, or a name has no source); or it has trailing bytes (bytes after the last complete pair that do not form a complete pair); or two modules have one name; or a length is over 4194304 | **uninterpreted.** Its hash is checked as for any bytes (`SHA256(bundle_data)`), so the hash check of section 9 is unaffected and may pass. Nothing is read from it, and no decision may be re-run from it: a reader that re-runs decisions refuses, "bundle not in the encoding" |
| is in the encoding and its `truc.bundle.json` source is exactly the 27 bytes above | the format of this document |
| is in the encoding and its `truc.bundle.json` source is, read as standard JSON, an object with **exactly one member**, named `schema` once escapes are resolved (the comparison is case-sensitive), whose value is a **non-empty string other than `truc.bundle/v1`**, the whole source being valid UTF-8, with insignificant white space allowed (before, between and after the tokens, as in JSON) and nothing else after the object | **NOT VERIFIED**, "requires a newer reader": the bundle may be in a newer format. Not invalid, not valid, and never read as a bundle without the marker module |
| is in the encoding and its `truc.bundle.json` source is anything else (not JSON, not an object, another or a repeated member, a name that is not `schema` after escapes such as `Schema`, a non-string or empty value, invalid UTF-8, a byte-order mark, anything but white space after the object, or `truc.bundle/v1` in any form but the exact 27 bytes) | an **error**: the marker cannot be read, so the file cannot be verified (it is never VALID) |
| is in the encoding and holds no `truc.bundle.json` module | a bundle without the marker module; its hash is `SHA256(bundle_data)` and it is not a failure |

A string escape that does not encode a valid Unicode scalar value (for example a lone surrogate such as `\ud800`) makes the marker invalid, an error.

A reader decodes the marker with a JSON decoder that compares member names as exact strings: one that matches names without regard to case, or ignores other members, does not meet these rules.

**Classify from the stored bytes (normative).** A verifier reads the marker from `bundle_data` exactly as the file stores it. It must not decode a stored bundle and encode it again before classifying: an encoder that adds the marker when it is absent would make a bundle without the marker module look as if it had one.

The hash checks of section 9 do not depend on the marker: the hash is over the bytes whatever they hold. The marker rules add outcomes to section 11 and change no hash.

The vector file gives two encodings of one synthetic pair of modules, with and without the marker module, with their bytes and hashes (section 12).

## 10. Integrity modes and witnesses

**Mode E (1)** is the base mode: everything above, with the writer holding the signing key. It detects any change that is not accompanied by a consistent rewrite and re-signing of the whole chain, which a holder of the key could do. A mode E file proves integrity against everyone but the key holder.

**Mode W (3)** adds an external witness: after each entry, the entry's head is written to an S3-compatible bucket with Object Lock in **COMPLIANCE** mode, and the entry carries a receipt. A rewritten and re-signed chain then disagrees with the locked heads.

* **Head object.** Key: `<artifact_id>/<sequence, 20 decimal digits, zero-padded>-<entry_hash, hex>`. Content (JSON, at most 4096 bytes): `{"format":"truc-worm-head/v1","artifact_id":"…","sequence":N,"entry_hash":"<hex>"}`.
* **Receipt** (`WormReceipt`): `lock_mode` is `COMPLIANCE`; `bucket` and `object_key` name the object (the key as above); `object_version` is non-empty; `etag`, `retention_until_unix_nanos` and `storage_identity` describe it. Storage layout, credentials and the transport are outside this document.

For a mode W file the verifier does the following (it needs read access to the bucket; without it, mode W cannot be fully checked):

1. Every entry must be recorded under mode W (an entry under another mode inside a mode W file is a downgrade) and must carry a `WormReceipt`.
2. For each entry, fetch the object the receipt names at its version. Its content must name this `artifact_id`, this sequence number and this entry hash; its `etag` must equal the receipt's when both are present; its retention must be COMPLIANCE with a retain-until date. A matching head whose retain-until date has passed is **lapsed**: it still matches, but the store no longer guarantees it (see the outcome below).
3. List every head under the prefix `<artifact_id>/`. A sequence number with two different hashes is a fork. A sequence number greater than the chain's length is a truncation. Any locked head at all under a file that is *not* mode W is a downgrade.

Modes H and P are reserved: a verifier must not report a file in those modes valid.

## 11. The verification procedure

**Inputs:** the artifact file; the trust-anchor writer public key (section 5); a recipient private key (section 4); optionally, access to the witness store (section 10).

**Outcomes:**

* **VALID:** every check passed, all signatures are real, and, for a mode W file, the witness was consulted and every head is within its retention.
* **INVALID:** a check failed. The verifier names each failing item. Anything that shows the file was altered, truncated, has two sections of one type, or was not written by the trust-anchor key is invalid.
* **NOT VERIFIED:** nothing failed, but something could not be established: the file carries content this version does not define (section 2, "Unrecognised content": a newer format than the verifier supports), an entry's decision record names a schema this version does not recognise (section 8), a mode W file with no witness available, a witnessed head whose retention has lapsed, a signature that is a development placeholder, or a development-only KEM. It is never reported as VALID.

An error that stops the procedure (a section that will not decrypt, a missing required section, a file that does not parse) is reported as a failure to verify, not as a verdict on the file; it is never VALID.

**Steps.** Each step uses only what the earlier ones have established.

1. **Parse** the file as `Artifact`. Require `format_version = 2`. Require at most one section of each type (a repeat is INVALID). Note any unrecognised content (section 2); it does not stop the procedure, and it makes the final outcome NOT VERIFIED unless a check fails.
2. **Integrity tree** (section 6). Require a stored tree. Recompute the root and compare it with `integrity_tree.root_hash`; if they differ, report INVALID, naming the header fields and sections whose stored per-item hash differs from the recomputation, and **stop**: no section can be trusted. Then require the stored `section_hashes` and `header_field_hashes` to equal the recomputation.
3. **Algorithm parameters** (section 4, "Consistency"): the KEM named in the header against the recipient headers.
4. **Open the content key**: find the recipient header whose fingerprint equals the supplied recipient key's, decapsulate and unwrap it. Decrypt the sections (3.1).
5. **Enrolment.** From `METADATA`, require that the trust-anchor fingerprint is listed in `enrolled_signing_key_fingerprints`.
6. **Seal signature.** Check `signature` over `integrity_tree.root_hash` (section 5).
7. **Chain.** Parse `AUDIT_CHAIN`. Check sequence, links and entry hashes (section 7), and the header's `audit_chain_head`. Check every entry's signature over `M_entry`. Report every failure, entry by entry.
8. **Witness** (section 10), for a mode W file, or whenever a witness store is supplied: with a store supplied, always look at what it holds under this `artifact_id`, whatever mode the file now claims.
9. **Policy bundles.** Every stored bundle's bytes must hash to its `bundle_hash` (section 9). For each stored bundle, decide whether it is in the encoding (section 9.1). A bundle that is not is uninterpreted: its hash is checked and nothing else is read from it. For a bundle that is, read the marker module `truc.bundle.json` from the stored bytes: a marker naming a schema this version does not recognise makes the file NOT VERIFIED ("requires a newer reader"), a marker that is not valid is an error, and a bundle without the marker module is read as one. Never classify a re-encoding.
10. **Records.** For each entry, parse its inline decision (section 8); an entry that holds a reference instead of an inline record has no record to read, and fails this step. A record naming a schema this version does not recognise makes that entry NOT VERIFIED (section 8) and skips the rest of this step for it. For a decision record (`truc.decision/v1` or `/v2`): require its `policy_bundle_sha256` to resolve to a stored bundle (or be `policy-bundle-unavailable`); require its `graph_data_sha256` to resolve (section 9). For a resolution record (`truc.resolution/v1`, section 8.1): require the checks of section 8.1, and, where `reevaluation` is present, require its `policy_bundle_sha256` and `graph_data_sha256` to resolve (section 9). Then apply the last-decision rule (section 9): the last decision record's `graph_data_sha256` is non-empty and equals the hash of the current `GRAPH_DATA`.

A verifier that stops at the first failure is conforming; one that reports every failure is more useful. The verdict is INVALID if any step failed, otherwise NOT VERIFIED if any outcome above was unresolved, otherwise VALID.

**Appending.** A writer adding an entry to an existing file should run this procedure first, with its own key as trust anchor, and refuse to append to a file that is not valid: an entry added to an altered chain would otherwise lend it credibility.

## 12. Test vectors

[`test-vectors/record-format-v2.json`](test-vectors/record-format-v2.json) is a complete synthetic artifact with every intermediate value written out. All names, identifiers, keys and decisions in it are made up, and its keys protect nothing. It contains:

* `artifact.file_base64`: the whole file (section 2), a mode E artifact with two entries, the four sections, one recipient and a valid seal. Under `artifact`, `content_key_hex` opens its sections, and `sections[]` gives every section's nonce, plaintext JSON and encrypted payload.
* `signing_key`: the Ed25519 and ML-DSA-65 public keys and the fingerprint (section 5). `artifact.seal_signature` and `artifact.entry_signatures` give both halves of the seal's and each entry's signature, and the message each signs, so a signature check can be tested on its own.
* `recipient`: an X-Wing key pair's seed and public key, the fingerprint (section 4), and a worked key wrapping (shared secret, ciphertext parts, wrapping key, additional data, nonce, wrapped key) that opens to `content_key_hex`.
* `artifact.header_field_hashes`, `artifact.section_hashes`, `artifact.integrity_root_hex`, and `empty_artifact` (a file with no sections): section 6.
* `chain`: the genesis head and three entries with their hashes and signature messages, the third using the reference form of a decision to test its hash (section 7); it is not in the artifact.
* `graph_data`: a canonical `GraphData` encoding and its hash (section 9). `graph_data_ordered`: a larger `GraphData` written in the order of section 9 (several datasets, systems and operations, including the systems `a` and `a-b`; two other kinds of node; three relationships), with its bytes and hash, and three reordered encodings of the same facts, each with a different hash. `graph_data_ordered_edge_cases`: a `GraphData` in the same order that exercises a missing and a non-string `system_id` on Operation nodes, a node with no labels and a node of the lower-case kind `dataset`, with its bytes and hash and three reordered encodings (operations by node id, the kind compared without regard to case, the unlabelled node first), each with a different hash.
* `policy_bundle_encoding`: two synthetic modules, `a.rego` and `b.rego`, given out of order, and the marker module; the bundle's bytes (section 9.1) with the marker module (99 bytes) and without it (48 bytes, the first 48 bytes of the other), each with its SHA-256.
* `resolutions`: a chain, from the same genesis head, of a `cases_enabled` marker, an `ESCALATE` decision record and an `approve` resolution (section 8.1), with every entry-hash input written out, followed by a fourth entry whose record names an unrecognised schema (`truc.resolution/v2`) to test the rule of section 8: a structurally valid, correctly linked entry that a reader must report NOT VERIFIED because it does not recognise the schema. None of the four is in the artifact above.

* `cases`: the outcome each of four files must get under section 11 and why. `valid` is the artifact above. `duplicate-section` is a second file (`file_base64`) with a repeated `GRAPH_DATA` section, **re-sealed and re-signed so that its tree, seal and chain are all consistent**: the duplicate is the only fault, and the expected outcome is INVALID. `unknown-field` is the artifact above with one undefined field (number 99) appended to the `Artifact` message: nothing the tree covers changes, every check passes, and the expected outcome is **NOT VERIFIED**. `altered-section` flips one byte of the `GRAPH_DATA` payload: INVALID, by the integrity tree. A mutation is given as an operation on the first file (`append_hex`, `flip_byte_offset`).

Two checkers are included. Neither is part of the format.

* [`test-vectors/check_vectors.py`](test-vectors/check_vectors.py) recomputes everything above that is a hash, a message or a key derivation (including both bundle encodings of section 9.1, rebuilt from the modules and their SHA-256, and the `graph_data_ordered` and `graph_data_ordered_edge_cases` graphs, which it checks are in the order of section 9, rebuilds, hashes, and compares with their reordered encodings), from the file bytes and the rules in this document, using only the Python standard library. It also classifies each case by structure (a repeated section type or a root mismatch is INVALID; an undefined field with a matching root is NOT VERIFIED) and compares that with `expected_outcome`, and classifies each `resolutions` entry's record by its `schema` field (section 8) against `expected_schema_outcome`. It exits non-zero on any difference.
* [`test-vectors/check_crypto`](test-vectors/check_crypto) (Go 1.27 or later, standard library only) verifies the Ed25519 and ML-DSA-65 halves of the seal and entry signatures with the empty ML-DSA context, confirms that a changed message fails, unwraps the content key from the vector's shared secret and decrypts every section to the plaintext shown. Run it with `go run . ../record-format-v2.json` in that directory.

The values were first produced by one implementation (the signatures and the key encapsulation by its post-quantum library); both checkers were written from this document, in other languages and with other libraries, and agree. Not checked by them, and to be tested by a verifier against the vector with its own library: the X-Wing decapsulation that produces the shared secret (the recipient's seed, public key and ciphertext are given, and the X-Wing draft has its own vectors), the signature on the `duplicate-section` file's seal (it is a valid seal over its own tree, made with the same key), and parsing the protobuf `Artifact` from `file_base64` with a real Protocol Buffers library (the Python checker reads it with a hand-written reader).

## 13. Versioning and what this document does not cover

**Versioning.** `format_version` names the layout of the whole file and of the integrity tree: a change to any hash input in sections 6 and 7 is a new `format_version`, and the layouts for a shipped version never change. The decision record's `schema` is versioned separately and may gain optional fields without a new schema. A future format version may replace the `lgt.io/truc/...` domain-separation constants with neutral ones; a verifier selects the constants by `format_version`, so files already written are unaffected.

**2026-11-23.** Added the resolution record, `truc.resolution/v1` (section 8.1): a second decision-record schema, for a human decision on an escalation and for the markers and outcomes around it. Added the rule that an entry's decision record naming a schema a verifier does not recognise is NOT VERIFIED rather than INVALID (section 8), and narrowed the last-decision rule of section 9 to the last *decision* record, skipping any resolution. `format_version` stays 2: no hash input in sections 6 or 7 changed, and a resolution entry is an ordinary `AuditChainEntry`. A verifier built to the text before this date reads an unrecognised schema as invalid under the rule then in force, and so reports a resolution entry INVALID, not NOT VERIFIED. Resolution records are read strictly (section 8.1): an unknown, duplicate or case-differing key is invalid, and new fields take a new schema value.

**2026-11-29.** Added the byte encoding of the policy bundle (section 9.1): `bundle_data` is the concatenation, in ascending order of module name, of `lp(name) || lp(source)`; the format marker module `truc.bundle.json`; and the rules for a bundle that is not in the encoding. Added a sentence to step 9 of section 11, and two vectors (section 12). `format_version` stays 2: no hash input in sections 6 or 7 changed, and `bundle_hash` is still `SHA256(bundle_data)`. The encoding was previously "not interpreted here". A bundle that does not decode strictly is uninterpreted: it is integrity-checked only, and nothing is read from it. A marker whose string escapes do not encode valid Unicode scalar values is invalid, an error.

**2026-12-22.** Fixed the order of `nodes` and `relationships` in `GraphData` (section 9, "The order of nodes and relationships"), which rule 3 had left open, so that one graph had more than one possible encoding and hash. Writers now write nodes by kind (`Dataset`, `System`, `Operation`, then any other kind), each group in ascending identifier order (operations by `system_id`, then `operation_id`), then relationships in ascending `relationship_id`, bytewise on UTF-8, and sort at write time. A verifier still hashes the graph as recorded and never re-orders it, so no existing record is read differently and no verification outcome changes. `format_version` stays 2: no hash input in sections 6 or 7 changed. Added one vector (section 12). A graph written in another order is still a graph that verifies; it is not in the writers' order.

**2026-12-23.** Wording and vectors only; no rule changed and no verification outcome changes. The first bullet of section 9, "The order of nodes and relationships", now opens with what appears in the record for the current `GRAPH_DATA` section (JSON) and for a superseded graph (base64), then gives the encoding rule. Added the vector `graph_data_ordered_edge_cases` (section 12) and its checks in `check_vectors.py` for cases the rule of 2026-12-22 already decides: an Operation with a missing or non-string `system_id`, a node with no labels, and a node of the lower-case kind `dataset`. The vector `graph_data_ordered` is unchanged.

**Not covered here:**

* how a policy bundle is evaluated, or what `context` and `action` contain (a verifier checks that the record is intact and refers to material held in the file; it does not re-run the decision);
* how a decision is re-run from a record to confirm it comes out the same;
* key custody, rotation and revocation, beyond the enrolment list and the trust anchor;
* where files are kept, how they are served and how access to them is controlled;
* modes H and P, and the reserved sections.

Corrections and extensions are welcome through the process in [CONTRIBUTING.md](CONTRIBUTING.md).
