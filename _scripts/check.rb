# Run after "bundle exec jekyll build". All checks are local.
require "json"
require "nokogiri"
require "uri"
require "yaml"

Dir.chdir(File.expand_path("..", __dir__))
lab = JSON.parse(File.read("_data/lab.json"))
errors = []
pages = Dir.glob("_site/**/*.html").to_h do |file|
  [file.delete_prefix("_site"), Nokogiri::HTML5(File.read(file, encoding: "UTF-8"))]
end
abort "Build the site first (bundle exec jekyll build)." unless pages.key?("/index.html")

config = YAML.safe_load_file("_config.yml")
base_url = config.fetch("url").delete_suffix("/") + config.fetch("baseurl", "").delete_suffix("/")
canonical_urls = pages.keys.to_h { |path| [path, base_url + path.delete_suffix("index.html")] }
sitemap = Nokogiri::XML(File.read("_site/sitemap.xml")) { |xml| xml.strict.nonet }
urls = sitemap.xpath("/s:urlset/s:url/s:loc", "s" => "http://www.sitemaps.org/schemas/sitemap/0.9").map(&:text)
errors << "Check sitemap URLs" unless urls.sort == canonical_urls.values.sort
robots = File.readlines("_site/robots.txt", chomp: true)
errors << "Check robots.txt sitemap" unless robots.include?("Sitemap: #{base_url}/sitemap.xml")

json_ld = pages.fetch("/index.html").at_css('script[type="application/ld+json"]')
website = json_ld && JSON.parse(json_ld.text)
unless website && website["url"] == "#{base_url}/" && website["name"] == lab.dig("lab", "name") &&
       website["alternateName"] == lab.dig("lab", "nameKo") &&
       website.dig("publisher", "member", "alternateName") == lab.dig("pi", "nameKo")
  errors << "Check homepage structured data"
end

titles, descriptions = [], []
pages.each do |path, doc|
  title = doc.at_css("title")&.text.to_s.strip
  description = doc.at_css('meta[name="description"]')&.[]("content").to_s.strip
  errors << "#{path} → missing or duplicate title" if title.empty? || titles.include?(title)
  errors << "#{path} → missing or duplicate description" if description.empty? || descriptions.include?(description)
  titles << title
  descriptions << description
  canonical = canonical_urls.fetch(path)
  unless doc.css('link[rel="canonical"]').map { |link| link["href"] } == [canonical] &&
         doc.at_css('meta[property="og:url"]')&.[]("content") == canonical
    errors << "#{path} → check canonical and Open Graph URLs"
  end
  doc.css("a[href], link[href], img[src], script[src]").each do |node|
    ref = node["href"] || node["src"]
    url = URI.join("http://localhost#{path}", URI::DEFAULT_PARSER.escape(ref, /[^[:ascii:]]| /))
    if node.name == "a" && url.is_a?(URI::HTTP) && url.host != "localhost"
      unless node["target"] == "_blank" && node["rel"].to_s.split.include?("noopener")
        errors << "#{path} → external link must open in a new tab with noopener: #{ref}"
      end
    end
    next unless url.host == "localhost"

    target = URI::DEFAULT_PARSER.unescape(url.path)
    target += "index.html" if target.end_with?("/")
    if !File.file?("_site#{target}")
      errors << "#{path} → missing file #{ref}"
    elsif url.fragment && pages.key?(target)
      id = URI::DEFAULT_PARSER.unescape(url.fragment)
      errors << "#{path} → missing anchor #{ref}" unless pages[target].at_xpath("//*[@id=$id]", nil, id: id)
    end
  end
  errors << "#{path} → missing image alt" if doc.at_css("img:not([alt])")
end

papers = lab.fetch("publications")
dois = papers.map { |p| p.fetch("doi").to_s }
papers.each_with_index do |paper, i|
  errors << "Check publications[#{i}].doi" unless dois[i].match?(%r{\A10\.\d{4,9}/\S+\z})
  errors << "Check publications[#{i}].type" unless %w[article review].include?(paper["type"])
  authors = paper["authors"]
  if !authors.is_a?(Array) || authors.empty? ||
     authors.any? { |a| !a.is_a?(String) || a.strip.empty? || a.match?(/\bet al\b/i) }
    errors << "Check publications[#{i}].authors"
    next
  end
  leads = paper["lab_leads"]
  errors << "Check publications[#{i}].lab_leads" unless leads.is_a?(Array) && (leads - authors).empty?
end
dois.map(&:downcase).tally.each do |doi, count|
  errors << "Repeated DOI: #{doi}" if count > 1
end
people = [lab.fetch("pi"), *lab.fetch("members"), *lab.fetch("alumni")]
lab_names = people.flat_map { |person| person.values_at("name", "author_alias") }.compact
{"/Publications/index.html" => papers, "/index.html" => papers.first(3)}.each do |path, expected|
  rows = pages.fetch(path).css(".paper")
  errors << "#{path} → check publication count" unless rows.size == expected.size
  expected.each_with_index do |paper, i|
    row = rows[i]
    next unless row
    doi = paper["doi"]
    errors << "#{path} → check DOI #{doi}" unless row.at_css("a")&.[]("href") == "https://doi.org/#{doi}"
    names = row.at_css(".authors")&.text&.split&.join(" ")
    errors << "#{path} → check authors for #{doi}" unless names == Array(paper["authors"]).join(", ")
    highlighted = row.css(".authors b").map(&:text)
    expected_names = Array(paper["authors"]).select { |author| lab_names.include?(author) }
    errors << "#{path} → check highlighted authors for #{doi}" unless highlighted == expected_names
  end
end

methods = lab.fetch("research").fetch("methods")
research = pages.fetch("/Research/index.html")
themes = lab.fetch("research").fetch("themes")
findings = pages.fetch("/index.html").css(".findings article")
errors << "Check home finding count" unless findings.size == themes.size
themes.each_with_index do |theme, i|
  selected = theme.fetch("selected_work", [])
  featured = selected.select { |work| work.key?("home_finding") }
  finding = findings[i]
  if featured.size == 1 && finding && !featured.first["home_finding"].to_s.strip.empty?
    work = featured.first
    topic = finding.at_css("h3 a")
    citation = finding.at_css(".finding-citation")
    unless topic && topic["href"] == "/Research/#theme-#{i + 1}" && topic.text.strip == theme["title"] &&
           finding.at_css("p")&.text == work["home_finding"] && citation && citation["href"] == "https://doi.org/#{work['doi']}"
      errors << "Check home finding and links for #{theme['title']}"
    end
  else
    errors << "Expected one home finding for #{theme['title']}"
  end
  links = research.css("#theme-#{i + 1} .selected-work a")
  errors << "Check selected work count for #{theme['title']}" unless links.size == selected.size
  selected.each_with_index do |work, j|
    doi = work.fetch("doi")
    paper = papers.find { |p| p["doi"] == doi }
    link = links[j]
    unless paper && link && link["href"] == "https://doi.org/#{doi}" && link["title"] == paper["title"] &&
           !work["label"].to_s.empty? && link.text.include?(work["label"]) && link.text.include?(paper["journal"])
      errors << "Check selected work for #{theme['title']}: #{doi}"
    end
  end
end
errors << "Unexpected Research AI label" if research.at_css("main").text.match?(/\bAI\b/i)
approaches = research.css(".approach")
errors << "Check research method count" unless approaches.size == methods.size
methods.each_with_index do |method, i|
  item = approaches[i]
  next unless item
  img = item.at_css("img")
  alt = method["alt"].to_s
  ai_alt = img&.[]("alt").to_s.match?(/AI-generated/i)
  unless ai_alt == method["illustration"]
    errors << "Check research.methods[#{i}] illustration alt text"
  end
  unless item.at_css("h3")&.text&.strip == method["title"] && img && img["src"].to_s.partition("?").first == method["image"] &&
         !alt.strip.empty? && img["alt"].to_s.include?(alt)
    errors << "Check research.methods[#{i}] title, image and alt text"
  end
end

profiles = pages.fetch("/People/index.html")
career = profiles.css(".pi-career li").map do |entry|
  entry.css("span").map { |part| part.text.strip }.join(" · ")
end
errors << "Check PI career order and text" unless career == lab.fetch("pi").fetch("career")
portraits = profiles.css(".portrait")
placeholders = profiles.css('img[src="/assets/profile-placeholder.webp"]')
errors << "Check portrait count" unless portraits.size == people.size
placeholders.each do |img|
  note = img.next_element
  errors << "Check the AI portrait notice" unless note&.classes&.include?("preview-note") && note.text.match?(/\bAI\b/i)
  errors << "Check the AI portrait alt text" unless img["alt"].to_s.match?(/AI-generated/i)
end
people.each_with_index do |person, i|
  next if person["image"].to_s.empty?
  errors << "Check portrait for #{person['name']}" unless portraits[i]&.[]("src") == person["image"]
end

settings = lab.fetch("lab")
hero = pages.fetch("/index.html").at_css(".hero-art")
if settings["heroImage"].to_s.empty?
  errors << "Unexpected home image" if hero
else
  img = hero&.at_css("img")
  alt = settings["heroAlt"].to_s.strip
  ai = settings["heroIllustration"]
  unless img && img["src"] == settings["heroImage"] && !alt.empty? && img["alt"].to_s.include?(alt)
    errors << "Check lab.heroImage and lab.heroAlt"
  end
  notice = hero&.at_css("figcaption")&.text.to_s.match?(/\bAI\b/i)
  unless notice == ai && img&.[]("alt").to_s.match?(/AI-generated/i) == ai
    errors << "Check lab.heroIllustration and the home image AI notice"
  end
end

abort errors.uniq.join("\n") unless errors.empty?
puts "OK · #{pages.size} pages · #{dois.size} DOI links · #{people.size} profiles"
