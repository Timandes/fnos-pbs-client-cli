import io
from contextlib import redirect_stdout
import tarfile
import tempfile
import unittest
from pathlib import Path

from scripts import ci


class ReleaseGateTests(unittest.TestCase):
    def test_requires_source_lock_and_matching_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "source.json"
            with self.assertRaisesRegex(ci.BuildError, "source"):
                ci.release_asset(missing, "v0.1.0", "a" * 64, "0.1.0")
            with self.assertRaisesRegex(ci.BuildError, "tag"):
                ci.release_asset(missing, "vother", "a" * 64, "0.1.0")

    def test_source_lock_rejects_wrong_payload_digest_and_unreviewed_lock(self):
        asset = {"asset": "complete-corresponding-source.tar.gz",
                 "sha256": "b" * 64, "package_sha256": "a" * 64,
                 "reviewed_for": "4.0.11-1"}
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "source.json"
            lock.write_text(ci.json.dumps(asset))
            with self.assertRaisesRegex(ci.BuildError, "source"):
                ci.release_asset(lock, "v0.1.0", "c" * 64, "0.1.0")
            with self.assertRaisesRegex(ci.BuildError, "source"):
                ci.release_asset(lock, "v0.1.0", "a" * 64, "0.1.0")

    def test_signed_release_requires_signature_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "test.fpk"
            with tarfile.open(archive, "w:gz") as f:
                member = tarfile.TarInfo("app.tgz")
                member.size = 6
                f.addfile(member, io.BytesIO(b"nested"))
            with self.assertRaisesRegex(ci.BuildError, "signature"):
                ci.require_signature(archive)

    def test_signature_diagnostics_are_allowlisted_and_do_not_relax_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "test.fpk"
            with tarfile.open(archive, "w:gz") as f:
                for name, data in [
                    ("./META-INF/signature.json", b"private contents"),
                    ("META-INF/checksums.json", b""),
                    ("arbitrary-private-name", b"private contents"),
                ]:
                    member = tarfile.TarInfo(name)
                    member.size = len(data)
                    f.addfile(member, io.BytesIO(data))
            out = io.StringIO()
            with redirect_stdout(out):
                ci.signature_diagnostics(archive)
            self.assertEqual(out.getvalue().splitlines(), [
                "signature record signature.json: absent",
                "signature record signature.sig: absent",
                "signature record META-INF/signature.json: present",
                "signature record META-INF/signature.sig: absent",
                "signature record META-INF/checksums.json: absent",
                "signature record META-INF/developer.crt: absent",
            ])
            with self.assertRaisesRegex(ci.BuildError, "signature"):
                ci.require_signature(archive)

    def test_signed_layout_required_records(self):
        expected = [
            "META-INF/signature.json",
            "META-INF/checksums.json",
            "META-INF/developer.crt",
        ]
        valid = [(f"./{name}", b"fixture", tarfile.REGTYPE) for name in expected]
        cases = {
            "native layout": (valid, True),
            "missing certificate": (valid[:-1], False),
            "empty certificate": (valid[:-1] + [(expected[-1], b"", tarfile.REGTYPE)], False),
            "duplicate alias": (valid + [(expected[0], b"fixture", tarfile.REGTYPE)], False),
            "certificate symlink": (valid[:-1] + [(expected[-1], b"", tarfile.SYMTYPE)], False),
            "obsolete layout": ([(name, b"fixture", tarfile.REGTYPE)
                                 for name in ("signature.json", "signature.sig")], False),
        }
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "test.fpk"
            for label, (members, succeeds) in cases.items():
                with self.subTest(case=label):
                    with tarfile.open(archive, "w:gz") as f:
                        for name, contents, entry_type in members:
                            member = tarfile.TarInfo(name)
                            member.type = entry_type
                            member.size = len(contents)
                            if entry_type == tarfile.SYMTYPE:
                                member.linkname = "elsewhere"
                            f.addfile(member, io.BytesIO(contents))
                    if succeeds:
                        ci.require_signature(archive)
                    else:
                        with self.assertRaisesRegex(ci.BuildError, "signature"):
                            ci.require_signature(archive)

    def test_download_source_does_not_require_release_and_checks_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            source.mkdir()
            destination = Path(tmp) / "artifact"
            asset = "reviewed.tar.gz"
            archive = source / asset
            archive.write_bytes(b"corresponding source fixture")
            expected = ci.b.digest(archive)
            with self.assertRaisesRegex(ci.BuildError, "SHA-256|checksum|hash|digest"):
                ci.stage_download_source(source, destination, asset, "a" * 64)
            self.assertFalse(destination.exists())
            ci.stage_download_source(source, destination, asset, expected)
            self.assertEqual((destination / asset).read_bytes(), archive.read_bytes())

    def test_download_source_rejects_missing_archive_and_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)
            asset = "reviewed.tar.gz"
            destination = source / "artifact"
            with self.assertRaisesRegex(ci.BuildError, "missing from checkout"):
                ci.stage_download_source(source, destination, asset, "a" * 64)
            target = source / "other.tar.gz"
            target.write_bytes(b"not a reviewed file in checkout")
            (source / asset).symlink_to(target)
            with self.assertRaisesRegex(ci.BuildError, "missing from checkout"):
                ci.stage_download_source(source, destination, asset, ci.b.digest(target))
            self.assertFalse(destination.exists())

    def test_release_source_requires_commit_and_evidence_for_exact_deb(self):
        source = {
            "asset": "corresponding-source.tar.gz",
            "sha256": "b" * 64,
            "package_sha256": "a" * 64,
            "reviewed_for": "4.0.11-1",
            "source_commit": "d" * 40,
            "source_evidence": "fixture release build manifest",
            "reviewed_by": "fixture reviewer",
            "coverage": sorted(ci.COVERAGE),
        }
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "release-source.lock.json"
            def review(data):
                lock.write_text(ci.json.dumps(data))
                return ci.release_asset(lock, "v0.1.0", "a" * 64, "0.1.0",
                                        expected_source_commit="d" * 40)
            self.assertEqual(review(source), (source["asset"], source["sha256"]))
            for key, value in [
                ("source_commit", "main"),
                ("source_commit", "d" * 12),
                ("source_commit", "e" * 40),
                ("source_evidence", ""),
                ("reviewed_for", "4.0.11-2"),
                ("package_sha256", "c" * 64),
            ]:
                with self.subTest(key=key, value=value):
                    with self.assertRaisesRegex(ci.BuildError, "corresponding source"):
                        review({**source, key: value})
