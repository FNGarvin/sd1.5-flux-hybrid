#!/usr/bin/env ruby
# frozen_string_literal: true

require 'fileutils'

# Configuration: Regex to find the artist name in binary data
# Uses a non-greedy capture (.*?) ending with the literal :1.35)
PATTERN = /in the style of (.*?):1\.35\)/n

def sanitize_filename(name)
  # 1. Decode to UTF-8 and strip whitespace
  name = name.encode('UTF-8', invalid: :replace, undef: :replace, replace: '')
             .strip

  # 2. Remove characters illegal on Windows/DOS/Linux: < > : " / \ | ? *
  # Also remove control characters (0-31)
  name = name.gsub(/[\0-\x1f\\\/.*?:"<>|]/, "")
             .gsub(/\.+$/, "") # Remove trailing dots (Windows issue)
             .strip

  # 3. Handle Windows Reserved Names (CON, NUL, COM1, etc.)
  reserved = %w[CON PRN AUX NUL COM1 COM2 COM3 COM4 COM5 COM6 COM7 COM8 COM9 LPT1 LPT2 LPT3 LPT4 LPT5 LPT6 LPT7 LPT8 LPT9]
  name = "_#{name}" if reserved.include?(name.upcase)

  # 4. Final fallback for empty strings
  name.empty? ? "unnamed_artist" : name
end

# Main loop: Iterates over files dropped on the script or passed via CLI
ARGV.each do |filepath|
  unless File.file?(filepath)
    puts "Skipping: #{filepath} (Not a valid file)"
    next
  end

  begin
    # Read first 10MB in binary mode to locate the metadata header
    content = File.binread(filepath, 10 * 1024 * 1024)

    if match = content.match(PATTERN)
      artist_name = match[1]
      clean_name  = sanitize_filename(artist_name)
      
      ext = File.extname(filepath)
      dir = File.dirname(filepath)
      new_filename = "#{clean_name}#{ext}"
      new_filepath = File.join(dir, new_filename)

      # Guard 1: Skip if the file is already named correctly
      if File.expand_path(filepath) == File.expand_path(new_filepath)
        puts "No action: #{new_filename} is already correctly named."
        next
      end

      # Guard 2: Destructive Overwrite Protection
      # If the target filename exists, we skip this file entirely to prevent data loss.
      if File.exist?(new_filepath)
        puts "Skipping: Cannot rename #{File.basename(filepath)} because #{new_filename} already exists."
        next
      end

      puts "Renaming: #{File.basename(filepath)} -> #{new_filename}"
      FileUtils.mv(filepath, new_filepath)
    else
      puts "No artist metadata found in: #{File.basename(filepath)}"
    end

  rescue StandardError => e
    puts "Error processing #{filepath}: #{e.message}"
  end
end
