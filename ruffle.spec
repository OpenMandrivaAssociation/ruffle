Name:           ruffle
Version:        20240119
Release:        2
Summary:        Adobe Flash Player emulator written in Rust
License:        Apache-2.0 OR MIT
URL:            https://ruffle.rs/
Source0:         https://github.com/ruffle-rs/ruffle/archive/refs/tags/ruffle-nightly-2024-01-19.tar.gz
Source1:        vendor.tar.xz
# Rust 1.100 cannot infer the time crate's owned format items.
# The same compiler rejects an unconstrained Result in wl-clipboard-rs.
# openssl-sys 0.9.98 rejects OpenSSL 4, and curl 8.5 reads OpenSSL 3 struct fields.
Patch0:         ruffle-openssl4.patch
#Source2:        cargo_config

BuildRequires:  cargo
BuildRequires:  rust-packaging
BuildRequires:  pkgconfig
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(python)
BuildRequires:  pkgconfig(gdk-3.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(x11)
BuildRequires:	jdk-current

%description
Ruffle is an Adobe Flash Player emulator written in the Rust programming
language. Ruffle targets both the desktop and the web using WebAssembly.

%prep
%autosetup -n %{name}-nightly-2024-01-19 -a1 -p1
# Cargo rejects a vendored file whose checksum no longer matches.
python - << 'PY'
import hashlib, json
from pathlib import Path
pairs = {
    "vendor/time/.cargo-checksum.json": "src/format_description/parse/mod.rs",
    "vendor/openssl-sys/.cargo-checksum.json": "build/main.rs",
    "vendor/curl-sys/.cargo-checksum.json": "curl/lib/vtls/openssl.c",
    "vendor/wl-clipboard-rs/.cargo-checksum.json": "src/copy.rs",
}
for checksum, rel in pairs.items():
    p = Path(checksum)
    data = json.loads(p.read_text())
    data["files"][rel] = hashlib.sha256((p.parent / rel).read_bytes()).hexdigest()
    p.write_text(json.dumps(data, separators=(",", ":")) + "\n")
PY
%cargo_prep -v vendor
# Git crates are vendored beside the crates.io ones. Keep every source
# replacement in the config file the prep macro writes.
sed -i 's/replace-with = "local-registry"/replace-with = "vendored-sources"/' .cargo/config.toml
grep -q '^\[source.vendored-sources\]' .cargo/config.toml || cat >> .cargo/config.toml <<'EOF'
[source.vendored-sources]
directory = "vendor"
EOF
cat >>.cargo/config.toml <<EOF
[source."git+https://github.com/gfx-rs/wgpu?branch=v0.18"]
git = "https://github.com/gfx-rs/wgpu"
branch = "v0.18"
replace-with = "vendored-sources"

[source."git+https://github.com/ruffle-rs/egui?branch=consume_keys"]
git = "https://github.com/ruffle-rs/egui"
branch = "consume_keys"
replace-with = "vendored-sources"

[source."git+https://github.com/ruffle-rs/h263-rs?rev=16700664e2b3334f0a930f99af86011aebee14cc"]
git = "https://github.com/ruffle-rs/h263-rs"
rev = "16700664e2b3334f0a930f99af86011aebee14cc"
replace-with = "vendored-sources"

[source."git+https://github.com/ruffle-rs/jpegxr?branch=ruffle"]
git = "https://github.com/ruffle-rs/jpegxr"
branch = "ruffle"
replace-with = "vendored-sources"

[source."git+https://github.com/ruffle-rs/nellymoser?rev=4a33521c29a918950df8ae9fe07e527ac65553f5"]
git = "https://github.com/ruffle-rs/nellymoser"
rev = "4a33521c29a918950df8ae9fe07e527ac65553f5"
replace-with = "vendored-sources"

[source."git+https://github.com/ruffle-rs/nihav-vp6?rev=83c7e1094d603d9fc1212d39d99abb17f3a3226b"]
git = "https://github.com/ruffle-rs/nihav-vp6"
rev = "83c7e1094d603d9fc1212d39d99abb17f3a3226b"
replace-with = "vendored-sources"

[source."git+https://github.com/ruffle-rs/rust-flash-lso?rev=2f976fb15b30aa4c5cb398710dc5e31a21004e57"]
git = "https://github.com/ruffle-rs/rust-flash-lso"
rev = "2f976fb15b30aa4c5cb398710dc5e31a21004e57"
replace-with = "vendored-sources"
EOF
rm -f .cargo/config


%build
%cargo_build

%install
#RUSTFLAGS=%%{rustflags} cargo install --root=%%{buildroot}%%{_prefix} --path .
# find out why this doesn't work
#%%cargo_install

install -Dm0755 target/release/ruffle_desktop %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE.md
%doc README.md
%{_bindir}/%{name}
