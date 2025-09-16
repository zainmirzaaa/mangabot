package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

// Request payload
type RecRequest struct {
	UserID int `json:"user_id"`
	TopK   int  `json:"top_k"`
}

// Response payload
type RecResponse struct {
	UserID int          `json:"user_id"`
	Recs   []MangaItem `json:"recs"`
	Source string      ` json:"source"`
	Error  string      `json:"error,omitempty"`
}

// Individual manga recommendation
type MangaItem struct {
	ID          int    `json:"id"`
	Title       string `json:"title"`
	Description string `json:"description"`
}

func main() {
	// CLI flags
	userID := flag.Int("user", 1, "User ID to fetch recommendations for")
	topK := flag.Int("k", 5, "Number of recommendations to fetch")
	apiURL := flag.String("url", getEnv("API_URL", "http://localhost:8000/recommend"), "Recommender API URL")
	flag.Parse()

	// Prepare request
	reqBody := RecRequest{UserID: *userID, TopK: *topK}
	data, err := json.Marshal(reqBody)
	if err != nil {
		fmt.Println("❌ Error encoding request:", err)
		os.Exit(1)
	}

	// Make request with timeout
	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Post(*apiURL, "application/json", bytes.NewReader(data))
	if err != nil {
		fmt.Println("❌ Request failed:", err)
		os.Exit(1)
	}
	defer resp.Body.Close()

	// Read response
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		fmt.Println("❌ Failed to read response:", err)
		os.Exit(1)
	}

	// Parse JSON
	var recResp RecResponse
	if err := json.Unmarshal(body, &recResp); err != nil {
		fmt.Println("❌ Failed to parse JSON:", err)
		fmt.Println("Raw response:", string(body))
		os.Exit(1)
	}

	// Check if backend returned error
	if recResp.Error != "" {
		fmt.Println(" Backend error:", recResp.Error)
		os.Exit(1)
	}

	// Pretty print results
	fmt.Printf(" Recommendations for user", recResp.UserID, recResp.Source)
	for i, rec := range recResp.Recs {
		fmt.Printf("%d. %s — %s\n", i+1, rec.Title, rec.Description)
	}
}

// Helper: read env var with default
func getEnv(key, fallback string) string {
	if val, ok := os.LookupEnv(key); ok {
		return val
	}
	return fallback
}
