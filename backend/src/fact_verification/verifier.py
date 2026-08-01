"""
Fact Verification & Multi-Source Cross-Referencing Engine.

Verifies candidate fact statements against reference articles, calculates token-overlap
similarity scores, determines confidence levels (HIGH, MEDIUM, LOW), and rejects unsupported facts.
"""

import re
from typing import Sequence

from backend.src.core.logging import logger
from backend.src.models.fact_verification import ConfidenceLevel, VerificationStatus
from backend.src.schemas.fact_verification import (
    BatchFactVerificationResponse,
    FactVerificationItemResponse,
    SupportingSourceDTO,
)
from backend.src.schemas.knowledge import ArticleInput


class FactVerificationEngine:
    """Production Fact Verification Engine."""

    def compute_token_similarity(self, text1: str, text2: str) -> float:
        """Computes Jaccard token overlap similarity between two text strings."""
        tokens1 = set(re.findall(r"\w+", text1.lower()))
        tokens2 = set(re.findall(r"\w+", text2.lower()))

        # Strip common stop words
        stopwords = {"the", "a", "an", "is", "are", "was", "were", "to", "in", "on", "at", "and", "or", "of", "for", "with"}
        tokens1 = tokens1 - stopwords
        tokens2 = tokens2 - stopwords

        if not tokens1 or not tokens2:
            return 0.0

        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        return len(intersection) / len(union) if union else 0.0

    def verify_statement(
        self, statement: str, reference_articles: list[ArticleInput]
    ) -> FactVerificationItemResponse:
        """Cross-references a single statement against candidate reference articles.

        Args:
            statement: Candidate factual statement.
            reference_articles: List of reference articles.

        Returns:
            FactVerificationItemResponse: Verified or rejected status DTO.
        """
        supporting: list[SupportingSourceDTO] = []
        seen_urls: set[str] = set()

        for art in reference_articles:
            if art.url in seen_urls:
                continue

            lines = [line.strip() for line in art.content.split("\n") if len(line.strip()) >= 20]
            max_line_sim = 0.0

            for line in lines:
                sim = self.compute_token_similarity(statement, line)
                if sim > max_line_sim:
                    max_line_sim = sim

            if max_line_sim >= 0.35:
                seen_urls.add(art.url)
                supporting.append(
                    SupportingSourceDTO(
                        url=art.url,
                        title=art.title,
                        trust_score=art.trust_score,
                        similarity_score=round(max_line_sim, 2),
                    )
                )

        # Classification logic based on source count and trust
        source_count = len(supporting)
        avg_trust = sum(s.trust_score for s in supporting) / source_count if source_count > 0 else 0.0
        avg_sim = sum(s.similarity_score for s in supporting) / source_count if source_count > 0 else 0.0

        # Score formula: combination of count, trust, and similarity
        score = min(1.0, round((avg_sim * 0.5) + (avg_trust * 0.3) + (min(source_count, 3) * 0.1), 2))

        confidence: ConfidenceLevel
        status: VerificationStatus
        reason: str | None = None

        if source_count >= 2 and avg_trust >= 0.75 and score >= 0.65:
            confidence = ConfidenceLevel.HIGH
            status = VerificationStatus.VERIFIED
        elif source_count >= 1 and (avg_trust >= 0.85 or avg_sim >= 0.55) and score >= 0.45:
            confidence = ConfidenceLevel.MEDIUM
            status = VerificationStatus.VERIFIED
        else:
            confidence = ConfidenceLevel.LOW
            status = VerificationStatus.REJECTED
            reason = (
                f"Fact rejected due to insufficient multi-source corroboration (corroborating sources: {source_count}, trust: {avg_trust:.2f})."
            )

        logger.info(f"Fact Verification: '{statement[:40]}...' -> status={status.value}, confidence={confidence.value}, score={score}")

        return FactVerificationItemResponse(
            statement=statement,
            status=status,
            confidence_level=confidence,
            verification_score=score,
            supporting_sources=supporting,
            rejection_reason=reason,
        )

    def verify_batch(
        self, statements: list[str], reference_articles: list[ArticleInput]
    ) -> BatchFactVerificationResponse:
        """Verifies a batch of statements, partitioning into verified and rejected facts.

        Args:
            statements: List of candidate statements.
            reference_articles: Reference source articles.

        Returns:
            BatchFactVerificationResponse DTO.
        """
        verified: list[FactVerificationItemResponse] = []
        rejected: list[FactVerificationItemResponse] = []

        for stmt in statements:
            res = self.verify_statement(stmt, reference_articles)
            if res.status == VerificationStatus.VERIFIED:
                verified.append(res)
            else:
                rejected.append(res)

        return BatchFactVerificationResponse(
            total_submitted=len(statements),
            total_verified=len(verified),
            total_rejected=len(rejected),
            verified_facts=verified,
            rejected_facts=rejected,
        )
