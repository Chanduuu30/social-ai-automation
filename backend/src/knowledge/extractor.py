"""
Multi-Article Knowledge Extraction & Synthesis Engine.

Extracts ground-truth facts, statistics, actionable tips, government guidelines,
helpline contacts, and source citations without inventing information.
"""

import re
from typing import Sequence

from backend.src.core.logging import logger
from backend.src.schemas.knowledge import (
    ArticleInput,
    FactItem,
    GovGuidelineItem,
    HelplineItem,
    ReferenceItem,
    StatisticItem,
    TipItem,
)


class KnowledgeExtractorEngine:
    """Production Knowledge Extraction & Article Merger Engine."""

    # Regex patterns for statistics, helplines, and government policy keywords
    STAT_PATTERNS = [
        re.compile(r"(\b\d+(\.\d+)?%)", re.I),                                      # Percentages: 85%, 12.5%
        re.compile(r"(\b(₹|\$|€|£)\s*\d+([,\.]\d+)?\s*(billion|million|crore|lakh|k)?\b)", re.I), # Currency
        re.compile(r"(\b\d{1,3}(,\d{3})+\b)", re.I),                               # Large numbers: 10,000
    ]

    HELPLINE_PATTERNS = [
        re.compile(r"(\b1800[-\s]?\d{3}[-\s]?\d{4}\b)", re.I),                 # Toll free: 1800-XXX-XXXX
        re.compile(r"(\b\+?91[-\s]?\d{10}\b)", re.I),                          # Indian phone numbers
        re.compile(r"(\b(108|112|100|101|102|1091|1930)\b)", re.I),            # Emergency helplines
        re.compile(r"(\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b)"),    # Helpline emails
    ]

    GOV_KEYWORDS = [
        "ministry", "scheme", "policy", "circular", "guideline", "pib",
        "government", "act", "section", "official notification", "yojana", "portal"
    ]

    TIP_STARTERS = [
        "ensure", "make sure", "always", "check", "apply", "register", "follow",
        "verify", "do not", "avoid", "remember to", "recommended to"
    ]

    def extract_knowledge(self, topic_query: str, articles: list[ArticleInput]) -> dict:
        """Merges multiple articles and extracts structured factual knowledge components.

        Args:
            topic_query: Topic query header string.
            articles: List of input ArticleInput DTOs.

        Returns:
            dict containing lists of facts, statistics, tips, gov_guidelines, helplines, references.
        """
        logger.info(f"Extracting knowledge for topic '{topic_query}' from {len(articles)} articles.")

        facts: list[FactItem] = []
        statistics: list[StatisticItem] = []
        tips: list[TipItem] = []
        gov_guidelines: list[GovGuidelineItem] = []
        helplines: list[HelplineItem] = []
        references: list[ReferenceItem] = []

        seen_facts: set[str] = set()
        seen_stats: set[str] = set()

        for article in articles:
            url = article.url
            trust = article.trust_score

            # Add reference citation
            references.append(
                ReferenceItem(title=article.title, url=url, trust_score=trust)
            )

            lines = [line.strip() for line in article.content.split("\n") if line.strip()]
            for line in lines:
                # 1. Helpline extraction
                for pat in self.HELPLINE_PATTERNS:
                    match = pat.search(line)
                    if match:
                        helpline_contact = match.group(0)
                        helplines.append(
                            HelplineItem(
                                name=f"Helpline ({article.title[:30]})",
                                contact=helpline_contact,
                                source_url=url,
                            )
                        )
                        break

                # 2. Statistics extraction
                for pat in self.STAT_PATTERNS:
                    match = pat.search(line)
                    if match:
                        stat_val = match.group(0)
                        if stat_val not in seen_stats:
                            seen_stats.add(stat_val)
                            statistics.append(
                                StatisticItem(
                                    metric=f"Stat: {stat_val}",
                                    value=stat_val,
                                    context=line[:200],
                                    source_url=url,
                                )
                            )
                        break

                # 3. Government Guidelines extraction
                lower_line = line.lower()
                if any(kw in lower_line for kw in self.GOV_KEYWORDS):
                    gov_guidelines.append(
                        GovGuidelineItem(
                            title=f"Policy/Guideline ({article.title[:30]})",
                            details=line,
                            source_url=url,
                        )
                    )

                # 4. Actionable Tips extraction
                if any(lower_line.startswith(starter) for starter in self.TIP_STARTERS):
                    tips.append(TipItem(tip=line, source_url=url))

                # 5. Verified Facts extraction (substantive factual sentences)
                if len(line) >= 30 and not any(kw in lower_line for kw in ["subscribe", "click here", "cookie"]):
                    norm_line = re.sub(r"\W+", "", lower_line)
                    if norm_line not in seen_facts and len(facts) < 15:
                        seen_facts.add(norm_line)
                        facts.append(
                            FactItem(
                                statement=line,
                                source_url=url,
                                trust_score=trust,
                            )
                        )

        return {
            "facts": [f.model_dump() for f in facts],
            "statistics": [s.model_dump() for s in statistics],
            "tips": [t.model_dump() for t in tips],
            "gov_guidelines": [g.model_dump() for g in gov_guidelines],
            "helplines": [h.model_dump() for h in helplines],
            "references": [r.model_dump() for r in references],
        }
