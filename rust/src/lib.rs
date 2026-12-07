#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']'".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':'".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}'".to_string()),
                }
            }
        }
    }
}

pub(crate) mod common {
    pub fn round4(value: f64) -> f64 {
        let scale = 10_000.0;
        let scaled = value.abs() * scale;
        let rounded = (scaled + 0.5).floor() / scale;
        if rounded == 0.0 {
            0.0
        } else if value < 0.0 {
            -rounded
        } else {
            rounded
        }
    }

    pub fn percentile(sorted: &[f64], p: f64) -> f64 {
        if sorted.is_empty() {
            return 0.0;
        }
        if sorted.len() == 1 {
            return sorted[0];
        }
        let idx = p.clamp(0.0, 1.0) * ((sorted.len() - 1) as f64);
        let lo = idx.floor() as usize;
        let hi = idx.ceil() as usize;
        let frac = idx - (lo as f64);
        sorted[lo] * (1.0 - frac) + sorted[hi] * frac
    }
}

pub mod toc_flow {
    use std::collections::BTreeMap;

    use crate::common::{percentile, round4};
    use crate::json::JsonValue;

    pub fn handle_analyze_toc_flow(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let items = payload
            .get("events")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "events must be a JSON array".to_string())?;

        if items.is_empty() {
            let mut res = BTreeMap::new();
            res.insert("event_count".to_string(), JsonValue::Int(0));
            res.insert("bottleneck_stage".to_string(), JsonValue::Str("none".to_string()));
            res.insert("flow_efficiency_pct".to_string(), JsonValue::Float(100.0));
            res.insert("total_wait_hours".to_string(), JsonValue::Float(0.0));
            res.insert("total_active_hours".to_string(), JsonValue::Float(0.0));
            res.insert("stages".to_string(), JsonValue::Object(BTreeMap::new()));
            res.insert("focusing_steps".to_string(), JsonValue::Array(Vec::new()));
            return Ok(JsonValue::Object(res));
        }

        let mut pickup_waits = Vec::with_capacity(items.len());
        let mut review_waits = Vec::with_capacity(items.len());
        let mut merge_waits = Vec::with_capacity(items.len());
        let mut deploy_waits = Vec::with_capacity(items.len());
        let mut total_active = 0.0_f64;

        for item in items {
            let obj = item
                .as_object()
                .ok_or_else(|| "Each workflow event must be an object".to_string())?;
            let commit_ts = obj.get("commit_ts").and_then(|v| v.as_f64()).unwrap_or(0.0);
            let review_start_ts = obj
                .get("review_start_ts")
                .and_then(|v| v.as_f64())
                .unwrap_or(commit_ts);
            let approval_ts = obj
                .get("approval_ts")
                .and_then(|v| v.as_f64())
                .unwrap_or(review_start_ts);
            let merge_ts = obj
                .get("merge_ts")
                .and_then(|v| v.as_f64())
                .unwrap_or(approval_ts);
            let deploy_ts = obj
                .get("deploy_ts")
                .and_then(|v| v.as_f64())
                .unwrap_or(merge_ts);
            let active_hrs = obj
                .get("active_coding_hours")
                .and_then(|v| v.as_f64())
                .unwrap_or(1.0)
                .max(0.0);

            pickup_waits.push(((review_start_ts - commit_ts) / 3600.0).max(0.0));
            review_waits.push(((approval_ts - review_start_ts) / 3600.0).max(0.0));
            merge_waits.push(((merge_ts - approval_ts) / 3600.0).max(0.0));
            deploy_waits.push(((deploy_ts - merge_ts) / 3600.0).max(0.0));
            total_active += active_hrs;
        }

        let stage_defs = [
            ("pickup_wait", &mut pickup_waits),
            ("review_wait", &mut review_waits),
            ("merge_wait", &mut merge_waits),
            ("deploy_wait", &mut deploy_waits),
        ];

        let mut stages_map = BTreeMap::new();
        let mut total_wait = 0.0_f64;
        let mut bottleneck_stage = "pickup_wait".to_string();
        let mut bottleneck_total = -1.0_f64;

        for (name, vec) in stage_defs {
            vec.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
            let sum: f64 = vec.iter().sum();
            let mean = sum / (vec.len() as f64);
            let p50 = percentile(vec, 0.50);
            let p90 = percentile(vec, 0.90);
            total_wait += sum;
            if sum > bottleneck_total {
                bottleneck_total = sum;
                bottleneck_stage = name.to_string();
            }
            let mut st = BTreeMap::new();
            st.insert("total_hours".to_string(), JsonValue::Float(round4(sum)));
            st.insert("mean_hours".to_string(), JsonValue::Float(round4(mean)));
            st.insert("p50_hours".to_string(), JsonValue::Float(round4(p50)));
            st.insert("p90_hours".to_string(), JsonValue::Float(round4(p90)));
            stages_map.insert(name.to_string(), JsonValue::Object(st));
        }

        let total_lead = total_active + total_wait;
        let flow_eff = if total_lead > 0.0 {
            (total_active / total_lead) * 100.0
        } else {
            100.0
        };

        let steps = vec![
            JsonValue::Str(format!("1. IDENTIFY constraint: '{bottleneck_stage}' accounts for {total:.2}h wait muda.", total = round4(bottleneck_total.max(0.0)))),
            JsonValue::Str(format!("2. EXPLOIT constraint: cap WIP and assign dedicated SLA for '{bottleneck_stage}'.")),
            JsonValue::Str("3. SUBORDINATE non-constraints: throttle upstream PR batch size to match constraint throughput.".to_string()),
            JsonValue::Str(format!("4. ELEVATE constraint: automate checks or expand reviewer pool on '{bottleneck_stage}'.")),
            JsonValue::Str("5. REPEAT: re-profile git/PR timeline after intervention to detect the next bottleneck.".to_string()),
        ];

        let mut res = BTreeMap::new();
        res.insert("event_count".to_string(), JsonValue::Int(items.len() as i64));
        res.insert("bottleneck_stage".to_string(), JsonValue::Str(bottleneck_stage));
        res.insert("flow_efficiency_pct".to_string(), JsonValue::Float(round4(flow_eff)));
        res.insert("total_wait_hours".to_string(), JsonValue::Float(round4(total_wait)));
        res.insert("total_active_hours".to_string(), JsonValue::Float(round4(total_active)));
        res.insert("stages".to_string(), JsonValue::Object(stages_map));
        res.insert("focusing_steps".to_string(), JsonValue::Array(steps));
        Ok(JsonValue::Object(res))
    }
}

pub mod bus_factor {
    use std::collections::BTreeMap;

    use crate::common::round4;
    use crate::json::JsonValue;

    pub fn handle_compute_bus_factor(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let records = payload
            .get("records")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "records must be a JSON array".to_string())?;
        let orphan_threshold = payload
            .get("orphan_threshold")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.70);

        let mut by_file: BTreeMap<String, BTreeMap<String, (f64, bool)>> = BTreeMap::new();
        let mut by_author_active: BTreeMap<String, f64> = BTreeMap::new();
        let mut total_lines = 0.0_f64;

        for rec in records {
            let obj = rec
                .as_object()
                .ok_or_else(|| "Each ownership record must be an object".to_string())?;
            let path = obj
                .get("path")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .trim()
                .to_string();
            let author = obj
                .get("author")
                .and_then(|v| v.as_str())
                .unwrap_or("unknown")
                .trim()
                .to_string();
            let lines = obj.get("lines").and_then(|v| v.as_f64()).unwrap_or(0.0).max(0.0);
            let active = obj.get("active").and_then(|v| v.as_bool()).unwrap_or(true);
            if path.is_empty() || lines <= 0.0 {
                continue;
            }
            total_lines += lines;
            if active {
                *by_author_active.entry(author.clone()).or_insert(0.0) += lines;
            }
            let file_map = by_file.entry(path).or_default();
            let entry = file_map.entry(author).or_insert((0.0, active));
            entry.0 += lines;
            entry.1 = entry.1 || active;
        }

        let mut active_shares: Vec<f64> = by_author_active.values().copied().collect();
        active_shares.sort_by(|a, b| b.partial_cmp(a).unwrap_or(std::cmp::Ordering::Equal));
        let mut repo_bus_factor = 0_i64;
        let mut covered = 0.0_f64;
        let target = total_lines * 0.50;
        for s in &active_shares {
            if covered >= target && total_lines > 0.0 {
                break;
            }
            covered += *s;
            repo_bus_factor += 1;
        }

        let mut repo_hhi = 0.0_f64;
        if total_lines > 0.0 {
            for s in &active_shares {
                let p = *s / total_lines;
                repo_hhi += p * p;
            }
        }

        let mut orphans = Vec::new();
        let mut critical_files = Vec::new();
        for (path, authors) in &by_file {
            let f_total: f64 = authors.values().map(|(l, _)| *l).sum();
            if f_total <= 0.0 {
                continue;
            }
            let inactive_lines: f64 = authors
                .values()
                .filter(|(_, act)| !*act)
                .map(|(l, _)| *l)
                .sum();
            let inactive_ratio = inactive_lines / f_total;
            let mut active_list: Vec<(&String, f64)> = authors
                .iter()
                .filter(|(_, (_, act))| *act)
                .map(|(a, (l, _))| (a, *l))
                .collect();
            active_list.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
            let file_bf = if active_list.is_empty() {
                0_i64
            } else {
                let mut c = 0.0_f64;
                let mut k = 0_i64;
                for (_, l) in &active_list {
                    if c >= f_total * 0.50 {
                        break;
                    }
                    c += *l;
                    k += 1;
                }
                k
            };

            if inactive_ratio >= orphan_threshold {
                let mut o = BTreeMap::new();
                o.insert("path".to_string(), JsonValue::Str(path.clone()));
                o.insert("inactive_ratio".to_string(), JsonValue::Float(round4(inactive_ratio)));
                o.insert("total_lines".to_string(), JsonValue::Float(round4(f_total)));
                orphans.push(JsonValue::Object(o));
            }
            if file_bf <= 1 {
                let mut cf = BTreeMap::new();
                cf.insert("path".to_string(), JsonValue::Str(path.clone()));
                cf.insert("bus_factor".to_string(), JsonValue::Int(file_bf));
                cf.insert(
                    "top_active_author".to_string(),
                    JsonValue::Str(
                        active_list
                            .first()
                            .map(|(a, _)| (*a).clone())
                            .unwrap_or_else(|| "none".to_string()),
                    ),
                );
                critical_files.push(JsonValue::Object(cf));
            }
        }

        let mut res = BTreeMap::new();
        res.insert("file_count".to_string(), JsonValue::Int(by_file.len() as i64));
        res.insert("total_lines".to_string(), JsonValue::Float(round4(total_lines)));
        res.insert("repo_bus_factor".to_string(), JsonValue::Int(repo_bus_factor));
        res.insert("repo_hhi".to_string(), JsonValue::Float(round4(repo_hhi)));
        res.insert("orphan_count".to_string(), JsonValue::Int(orphans.len() as i64));
        res.insert("code_orphans".to_string(), JsonValue::Array(orphans));
        res.insert("single_owner_files".to_string(), JsonValue::Array(critical_files));
        Ok(JsonValue::Object(res))
    }
}

pub mod tectonic {
    use std::collections::{BTreeMap, BTreeSet};

    use crate::common::round4;
    use crate::json::JsonValue;

    fn top_module(path: &str) -> String {
        let trimmed = path.trim().trim_start_matches("./");
        match trimmed.split('/').next() {
            Some(seg) if !seg.is_empty() => seg.to_string(),
            _ => "root".to_string(),
        }
    }

    pub fn handle_detect_tectonic_faults(
        payload: &BTreeMap<String, JsonValue>,
    ) -> Result<JsonValue, String> {
        let commits = payload
            .get("commits")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "commits must be a JSON array".to_string())?;
        let min_support = payload
            .get("min_support")
            .and_then(|v| v.as_i64())
            .unwrap_or(2)
            .max(1) as usize;
        let min_jaccard = payload
            .get("min_jaccard")
            .and_then(|v| v.as_f64())
            .unwrap_or(0.30);

        let mut file_freq: BTreeMap<String, usize> = BTreeMap::new();
        let mut pair_freq: BTreeMap<(String, String), usize> = BTreeMap::new();
        let mut total_touches = 0_usize;

        for c in commits {
            let Some(arr) = c.as_array() else {
                continue;
            };
            let mut uniq: BTreeSet<String> = BTreeSet::new();
            for item in arr {
                if let Some(s) = item.as_str() {
                    let norm = s.trim().to_string();
                    if !norm.is_empty() {
                        uniq.insert(norm);
                    }
                }
            }
            let files: Vec<String> = uniq.into_iter().collect();
            for f in &files {
                *file_freq.entry(f.clone()).or_insert(0) += 1;
                total_touches += 1;
            }
            for i in 0..files.len() {
                for j in (i + 1)..files.len() {
                    let key = (files[i].clone(), files[j].clone());
                    *pair_freq.entry(key).or_insert(0) += 1;
                }
            }
        }

        let mut shannon_entropy = 0.0_f64;
        if total_touches > 0 {
            let tot = total_touches as f64;
            for &cnt in file_freq.values() {
                let p = (cnt as f64) / tot;
                if p > 0.0 {
                    shannon_entropy -= p * p.log2();
                }
            }
        }

        let mut faults = Vec::new();
        for ((a, b), co) in &pair_freq {
            if *co < min_support {
                continue;
            }
            let fa = file_freq[a];
            let fb = file_freq[b];
            let union = fa + fb - *co;
            let jaccard = if union > 0 {
                (*co as f64) / (union as f64)
            } else {
                0.0
            };
            if jaccard < min_jaccard {
                continue;
            }
            let cross_boundary = top_module(a) != top_module(b);
            let mut entry = BTreeMap::new();
            entry.insert("file_a".to_string(), JsonValue::Str(a.clone()));
            entry.insert("file_b".to_string(), JsonValue::Str(b.clone()));
            entry.insert("co_changes".to_string(), JsonValue::Int(*co as i64));
            entry.insert("jaccard".to_string(), JsonValue::Float(round4(jaccard)));
            entry.insert("cross_module".to_string(), JsonValue::Bool(cross_boundary));
            faults.push(JsonValue::Object(entry));
        }

        faults.sort_by(|x, y| {
            let jx = x.as_object().and_then(|m| m.get("jaccard")).and_then(|v| v.as_f64()).unwrap_or(0.0);
            let jy = y.as_object().and_then(|m| m.get("jaccard")).and_then(|v| v.as_f64()).unwrap_or(0.0);
            jy.partial_cmp(&jx).unwrap_or(std::cmp::Ordering::Equal)
        });

        let mut res = BTreeMap::new();
        res.insert("commit_count".to_string(), JsonValue::Int(commits.len() as i64));
        res.insert("unique_files".to_string(), JsonValue::Int(file_freq.len() as i64));
        res.insert("shannon_entropy".to_string(), JsonValue::Float(round4(shannon_entropy)));
        res.insert("fault_count".to_string(), JsonValue::Int(faults.len() as i64));
        res.insert("faults".to_string(), JsonValue::Array(faults));
        Ok(JsonValue::Object(res))
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(message: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(message.to_string()));
    JsonValue::Object(map)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing string field 'op'");
    };
    let empty = std::collections::BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut res = std::collections::BTreeMap::new();
            res.insert("worker".to_string(), JsonValue::Str("toc-flow-worker".to_string()));
            res.insert("version".to_string(), JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()));
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "analyze_toc_flow" => match toc_flow::handle_analyze_toc_flow(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        "compute_bus_factor" => match bus_factor::handle_compute_bus_factor(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        "detect_tectonic_faults" => match tectonic::handle_detect_tectonic_faults(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ping_and_toc_flow() {
        let req = json::parse_json(
            r#"{"op":"analyze_toc_flow","payload":{"events":[{"commit_ts":0,"review_start_ts":3600,"approval_ts":18000,"merge_ts":21600,"deploy_ts":25200,"active_coding_hours":2.0}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let obj = resp.as_object().unwrap();
        assert_eq!(obj.get("ok").and_then(|v| v.as_bool()), Some(true));
        let res = obj.get("result").unwrap().as_object().unwrap();
        assert_eq!(
            res.get("bottleneck_stage").and_then(|v| v.as_str()),
            Some("review_wait")
        );
    }

    #[test]
    fn test_bus_factor_and_orphans() {
        let req = json::parse_json(
            r#"{"op":"compute_bus_factor","payload":{"records":[{"path":"core/a.py","author":"alice","lines":80,"active":false},{"path":"core/a.py","author":"bob","lines":20,"active":true}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("orphan_count").and_then(|v| v.as_i64()), Some(1));
    }

    #[test]
    fn test_tectonic_faults() {
        let req = json::parse_json(
            r#"{"op":"detect_tectonic_faults","payload":{"commits":[["a/x.py","b/y.py"],["a/x.py","b/y.py"],["c/z.py"]],"min_support":2,"min_jaccard":0.5}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("fault_count").and_then(|v| v.as_i64()), Some(1));
    }
}
