package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
)

func localRepo(t *testing.T) (string, string) {
	t.Helper()
	root := t.TempDir()
	g := func(args ...string) string {
		t.Helper()
		c := exec.Command("git", args...)
		c.Dir = root
		b, err := c.CombinedOutput()
		if err != nil {
			t.Fatalf("git %v: %v %s", args, err, b)
		}
		return strings.TrimSpace(string(b))
	}
	g("init", "-q")
	g("config", "user.name", "Core Tests")
	g("config", "user.email", "test@example.invalid")
	if err := os.WriteFile(filepath.Join(root, "README.md"), []byte("before\n"), 0644); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink("README.md", filepath.Join(root, "link.md")); err != nil {
		t.Fatal(err)
	}
	g("add", ".")
	g("commit", "-qm", "base")
	base := g("rev-parse", "HEAD")
	if err := os.WriteFile(filepath.Join(root, "README.md"), []byte("later commit\n"), 0644); err != nil {
		t.Fatal(err)
	}
	g("commit", "-qam", "later")
	return root, base
}
func putProposal(t *testing.T, files []file) string {
	t.Helper()
	b, err := json.Marshal(proposal{Files: files})
	if err != nil {
		t.Fatal(err)
	}
	f := filepath.Join(t.TempDir(), "fixture.json")
	if err = os.WriteFile(f, b, 0600); err != nil {
		t.Fatal(err)
	}
	return f
}
func read(t *testing.T, path string) string {
	t.Helper()
	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return string(b)
}
func result(t *testing.T, out string) manifest {
	t.Helper()
	var m manifest
	if err := json.Unmarshal([]byte(read(t, filepath.Join(out, "result.json"))), &m); err != nil {
		t.Fatal(err)
	}
	return m
}
func TestMockPinsCommitCapturesPatchAndTest(t *testing.T) {
	root, sha := localRepo(t)
	out := filepath.Join(t.TempDir(), "job")
	mock := putProposal(t, []file{{"README.md", "after\n"}, {"created.txt", "new\n"}})
	err := run([]string{"-repo", root, "-commit", sha, "-out", out, "-file", "README.md", "-file", "created.txt", "-mock", mock,
		"--", "sh", "-c", "grep -x after README.md && grep -x new created.txt"})
	if err != nil {
		t.Fatal(err)
	}
	m := result(t, out)
	if m.Status != "completed" || m.Test != "passed" || m.Commit != sha {
		t.Fatalf("%+v", m)
	}
	patch := read(t, filepath.Join(out, "changes.patch"))
	for _, v := range []string{"-before", "+after", "+new"} {
		if !strings.Contains(patch, v) {
			t.Fatalf("%q missing from %s", v, patch)
		}
	}
	if read(t, filepath.Join(root, "README.md")) != "later commit\n" {
		t.Fatal("source checkout was changed")
	}
	if !strings.Contains(read(t, filepath.Join(out, "test.log")), "after") {
		t.Fatal("no test output")
	}
}
func TestRejectsUnapprovedSymlinkAndTraversal(t *testing.T) {
	root, sha := localRepo(t)
	for _, tc := range []struct{ allow, proposed string }{{"README.md", "secret.md"}, {"link.md", "link.md"}, {"README.md", "../escape"}} {
		t.Run(tc.proposed, func(t *testing.T) {
			out := filepath.Join(t.TempDir(), "job")
			mock := putProposal(t, []file{{tc.proposed, "new\n"}})
			if err := run([]string{"-repo", root, "-commit", sha, "-out", out, "-file", tc.allow, "-mock", mock}); err == nil {
				t.Fatal("unsafe change accepted")
			}
			if result(t, out).Status != "failed" {
				t.Fatal("unexpected success")
			}
			if _, err := os.Stat(filepath.Join(out, "changes.patch")); !os.IsNotExist(err) {
				t.Fatal("unsafe output patch")
			}
		})
	}
}
func TestFailedTestRetainsArtifacts(t *testing.T) {
	root, sha := localRepo(t)
	out := filepath.Join(t.TempDir(), "job")
	mock := putProposal(t, []file{{"README.md", "after\n"}})
	if err := run([]string{"-repo", root, "-commit", sha, "-out", out, "-file", "README.md", "-mock", mock, "--", "sh", "-c", "echo test-failed; exit 4"}); err == nil {
		t.Fatal("expected failure")
	}
	m := result(t, out)
	if m.Status != "failed" || m.Test != "failed" {
		t.Fatalf("%+v", m)
	}
	if !strings.Contains(read(t, filepath.Join(out, "test.log")), "test-failed") {
		t.Fatal("missing diagnostic")
	}
	read(t, filepath.Join(out, "changes.patch"))
}
func TestOllamaHTTPContract(t *testing.T) {
	root, sha := localRepo(t)
	out := filepath.Join(t.TempDir(), "job")
	counts := make(chan int, 10)
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		counts <- 1
		var req struct {
			Model   string
			Stream  bool
			Options map[string]int
		}
		if r.Method != "POST" || r.URL.Path != "/api/chat" || json.NewDecoder(r.Body).Decode(&req) != nil || req.Model != "test-model" || req.Stream || req.Options["num_predict"] != 80 {
			t.Error("incorrect Ollama request")
			http.Error(w, "unexpected request", 400)
			return
		}
		p, _ := json.Marshal(proposal{Files: []file{{"README.md", "ollama result\n"}}})
		_ = json.NewEncoder(w).Encode(map[string]any{"message": map[string]string{"content": string(p)}})
	}))
	defer server.Close()
	err := run([]string{"-repo", root, "-commit", sha, "-out", out, "-file", "README.md", "-ollama", server.URL, "-model", "test-model", "-task", "Update README", "-max-tokens", "80"})
	if err != nil {
		t.Fatal(err)
	}
	if len(counts) != 1 || result(t, out).Provider != "ollama" {
		t.Fatal("expected exactly one call")
	}
	if !strings.Contains(read(t, filepath.Join(out, "changes.patch")), "ollama result") {
		t.Fatal("missing model change")
	}
}
func TestRefusesRedirect(t *testing.T) {
	root, sha := localRepo(t)
	out := filepath.Join(t.TempDir(), "job")
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/api/chat" {
			t.Error("unexpected redirect follow")
		}
		http.Redirect(w, r, "/unexpected", http.StatusTemporaryRedirect)
	}))
	defer server.Close()
	err := run([]string{"-repo", root, "-commit", sha, "-out", out, "-file", "README.md", "-ollama", server.URL, "-model", "test", "-task", "Update README"})
	if err == nil || !strings.Contains(err.Error(), "307") {
		t.Fatalf("expected hard stop, got %v", err)
	}
}
