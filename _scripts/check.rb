# Run after "bundle exec jekyll build". All checks are local.
require "json"
require "nokogiri"
require "uri"

Dir.chdir(File.expand_path("..", __dir__))
lab = JSON.parse(File.read("_data/lab.json"))
errors = []
pages = Dir.glob("_site/**/*.html").to_h do |file|
  [file.delete_prefix("_site"), Nokogiri::HTML5(File.read(file, encoding: "UTF-8"))]
end
abort "Build the site first (bundle exec jekyll build)." unless pages.key?("/index.html")

pages.each do |path, doc|
  doc.css("a[href], link[href], img[src], script[src]").each do |node|
    ref = node["href"] || node["src"]
    url = URI.join("http://localhost#{path}", URI::DEFAULT_PARSER.escape(ref, /[^[:ascii:]]| /))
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
dois.each_with_index do |doi, i|
  errors << "Check publications[#{i}].doi" unless doi.match?(%r{\A10\.\d{4,9}/\S+\z})
end
dois.map(&:downcase).tally.each do |doi, count|
  errors << "Repeated DOI: #{doi}" if count > 1
end
links = pages.fetch("/Publications/index.html").css(".paper a").map { |a| a["href"] }
errors << "Check the DOI links in Publications" unless links == dois.map { |doi| "https://doi.org/#{doi}" }

people = [lab.fetch("pi"), *lab.fetch("members"), *lab.fetch("alumni")]
profiles = pages.fetch("/People/index.html")
portraits = profiles.css(".portrait")
placeholders = profiles.css('img[src="/assets/profile-placeholder.webp"]')
unless placeholders.empty?
  notice = profiles.at_css(".preview-note")&.text
  errors << "Check the AI portrait notice" unless notice&.match?(/AI-generated/i)
  placeholders.each do |img|
    errors << "Check the AI portrait alt text" unless img["alt"].to_s.match?(/AI-generated/i)
  end
end
people.each_with_index do |person, i|
  next if person["image"].to_s.empty?
  errors << "Check portrait for #{person['name']}" unless portraits[i]&.[]("src") == person["image"]
end
hero = lab.fetch("lab")["heroImage"]
if !hero.to_s.empty? && pages["/index.html"].at_css(".hero-art img")&.[]("src") != hero
  errors << "lab.heroImage is not displayed. Check the preview image in index.html."
end

abort errors.uniq.join("\n") unless errors.empty?
puts "OK · #{pages.size} pages · #{dois.size} DOI links · #{people.size} profiles"
